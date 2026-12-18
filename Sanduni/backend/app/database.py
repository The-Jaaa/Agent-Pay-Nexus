import os

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, sessionmaker


DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./agentpay.db")
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def initialize_database():
    Base.metadata.create_all(engine)
    with engine.begin() as connection:
        guard = "IF NOT EXISTS " if connection.dialect.name == "postgresql" else ""
        if "daily_limit" not in {col["name"] for col in inspect(connection).get_columns("accounts")}:
            connection.execute(text(f"ALTER TABLE accounts ADD COLUMN {guard}daily_limit NUMERIC(12,2) NOT NULL DEFAULT 500.00"))
        product_columns = {col["name"] for col in inspect(connection).get_columns("products")}
        for column, definition in (("category", "VARCHAR(60)"), ("image_url", "VARCHAR(200)")):
            if column not in product_columns:
                connection.execute(text(f"ALTER TABLE products ADD COLUMN {guard}{column} {definition}"))


def write_db():
    with SessionLocal() as db:
        # SQLite ignores FOR UPDATE. Reserve its write lock before reading workflow state.
        if db.bind.dialect.name == "sqlite":
            db.execute(text("BEGIN IMMEDIATE"))
        try:
            yield db
            db.commit()
        except IntegrityError as exc:
            from .transport import fail

            db.rollback()
            fail(409, "concurrent_conflict", "A concurrent update conflicted with this request")
        except Exception:
            db.rollback()
            raise

