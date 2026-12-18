import json
from collections import Counter
from decimal import Decimal
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect, select, text
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app import database
from app.database import Base, get_db
from app.demo_data import clear_all_component_data, seed
from app.main import app
from app.models import Product


SANDUNI = Path(__file__).resolve().parents[2]
CATALOGUE = SANDUNI / "backend/app/data/catalogue.json"
IMAGES = SANDUNI / "frontend/public/catalogue"


@pytest.fixture
def data():
    return json.loads(CATALOGUE.read_text(encoding="utf-8"))


@pytest.fixture
def db():
    engine = create_engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    with Session(engine, autoflush=False, expire_on_commit=False) as session:
        yield session
    engine.dispose()


@pytest.fixture
def full_client(db, monkeypatch):
    monkeypatch.setenv("AGENTPAY_CATALOGUE", "full")
    seed(db)
    db.commit()
    app.dependency_overrides[get_db] = lambda: db
    try:
        with TestClient(app) as client:
            yield client
    finally:
        app.dependency_overrides.pop(get_db, None)


def test_catalogue_snapshot_and_images(data):
    assert 150 <= len(data) <= 200
    assert len({row["id"] for row in data}) == len(data)
    assert len({row["category"] for row in data}) == 22
    assert not {"vehicle", "motorcycle"} & {row["category"] for row in data}
    size = 0
    for row in data:
        assert 1 <= len(row["name"]) <= 160
        assert Decimal(row["price"]) > 0
        assert row["stock"] >= 1
        assert row["image_url"] == f"/catalogue/{row['id']}.webp"
        image = (IMAGES / f"{row['id']}.webp").read_bytes()
        assert image[:4] == b"RIFF" and image[8:12] == b"WEBP"
        size += len(image)
    assert size < 5_000_000


def test_full_seed_is_default_idempotent_and_preserves_changes(db, monkeypatch, data):
    monkeypatch.delenv("AGENTPAY_CATALOGUE")
    seed(db)
    seed(db)
    db.commit()
    assert len(db.scalars(select(Product)).all()) == len(data) + 3
    imported = db.get(Product, data[0]["id"])
    imported.stock = 2
    imported.price = Decimal("1.25")
    sony = db.get(Product, "product-sony")
    sony.stock = 0
    db.commit()
    seed(db)
    db.commit()
    assert len(db.scalars(select(Product)).all()) == len(data) + 3
    assert (imported.stock, imported.price, sony.stock) == (2, Decimal("1.25"), 0)


def test_basic_seed_preserves_original_products(db, monkeypatch):
    monkeypatch.setenv("AGENTPAY_CATALOGUE", "basic")
    seed(db)
    products = {row.id: row for row in db.scalars(select(Product))}
    assert set(products) == {"product-sony", "product-jbl", "product-keyboard"}
    assert products["product-sony"].category == products["product-jbl"].category == "headphones"
    assert products["product-keyboard"].category == "keyboards"
    assert all(row.image_url is None for row in products.values())
    assert products["product-sony"].price == Decimal("128.00")


def test_reset_restores_full_seed(db, monkeypatch, data):
    monkeypatch.setenv("AGENTPAY_CATALOGUE", "full")
    seed(db)
    db.get(Product, data[0]["id"]).stock = 0
    db.commit()
    clear_all_component_data(db)
    seed(db)
    db.commit()
    assert len(db.scalars(select(Product)).all()) == len(data) + 3
    assert db.get(Product, data[0]["id"]).stock == data[0]["stock"]


def test_existing_product_columns_are_added_without_overwriting_rows(tmp_path, monkeypatch):
    engine = create_engine(f"sqlite:///{(tmp_path / 'legacy.db').as_posix()}")
    try:
        with engine.begin() as connection:
            connection.execute(text("""
                CREATE TABLE products (
                    id VARCHAR(40) PRIMARY KEY, merchant_id VARCHAR(40), name VARCHAR(160),
                    description TEXT, price NUMERIC(12, 2), currency VARCHAR(3),
                    stock INTEGER, active BOOLEAN
                )
            """))
            connection.execute(text("""
                INSERT INTO products VALUES ('product-sony', 'merchant-demo', 'Sony WH-CH720N',
                    'Wireless noise-cancelling headphones', 128, 'USD', 3, TRUE)
            """))
        monkeypatch.setattr(database, "engine", engine)
        monkeypatch.setenv("AGENTPAY_CATALOGUE", "basic")
        database.initialize_database()
        database.initialize_database()
        columns = {column["name"]: column for column in inspect(engine).get_columns("products")}
        assert columns["category"]["nullable"] and columns["image_url"]["nullable"]
        with Session(engine) as session:
            seed(session)
            session.commit()
            sony = session.get(Product, "product-sony")
            assert (sony.stock, sony.price, sony.category, sony.image_url) == (3, Decimal("128.00"), None, None)
            assert len(session.scalars(select(Product)).all()) == 3
    finally:
        engine.dispose()


@pytest.mark.parametrize("query, expected", [
    ("mascara lash princess", "product-dj-1"),
    ("translucent formula", "product-dj-3"),
    ("chic cosmetics", "product-dj-4"),
    ("home-decoration", None),
])
def test_catalogue_search_matches_name_description_brand_and_category(full_client, query, expected):
    response = full_client.get("/api/merchant/products", params={"q": query})
    assert response.status_code == 200
    rows = response.json()
    if expected:
        assert expected in {row["id"] for row in rows}
    else:
        assert rows and {row["category"] for row in rows} == {"home-decoration"}


def test_category_filter_paging_and_counts(full_client, db, data):
    products = full_client.get("/api/merchant/products").json()
    assert len(products) == len(data) + 3
    assert products == sorted(products, key=lambda row: (Decimal(row["price"]), row["id"]))
    assert full_client.get("/api/merchant/products", params={"limit": 24, "offset": 24}).json() == products[24:48]
    assert full_client.get("/api/merchant/products", params={"offset": 180}).json() == products[180:]
    beauty = [row for row in products if row["category"] == "beauty"]
    assert full_client.get("/api/merchant/products", params={"category": "beauty"}).json() == beauty
    assert full_client.get("/api/merchant/products", params={"category": "beauty", "limit": 2, "offset": 1}).json() == beauty[1:3]
    for params in ({"limit": 0}, {"limit": 101}, {"offset": -1}):
        assert full_client.get("/api/merchant/products", params=params).status_code == 422
    db.get(Product, "product-dj-1").active = False
    db.commit()
    expected = Counter(row["category"] for row in products if row["id"] != "product-dj-1")
    categories = full_client.get("/api/merchant/categories").json()
    assert categories == sorted(categories, key=lambda row: row["label"])
    assert {row["slug"]: row["count"] for row in categories} == expected


def test_original_product_contract(full_client):
    sony, = full_client.get("/api/merchant/products", params={"q": "Sony WH-CH720N"}).json()
    assert sony == {
        "id": "product-sony", "name": "Sony WH-CH720N", "description": "Wireless noise-cancelling headphones",
        "price": "128.00", "currency": "USD", "stock": 12, "category": "headphones", "image_url": None,
    }
