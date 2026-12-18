"""Import the DummyJSON demo catalogue and its thumbnails for offline use."""

import json
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from pathlib import Path
from time import sleep
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


SANDUNI = Path(__file__).resolve().parents[1]
CATALOGUE = SANDUNI / "backend/app/data/catalogue.json"
IMAGES = SANDUNI / "frontend/public/catalogue"
SOURCE = "https://dummyjson.com/products?limit=0"
EXCLUDED = {"vehicle", "motorcycle"}
MAX_IMAGE_BYTES = 5_000_000


def fetch(url: str, host: str) -> bytes:
    endpoint = urlsplit(url)
    if endpoint.scheme != "https" or endpoint.hostname != host:
        raise ValueError(f"Unexpected source for {host}")
    for attempt in range(4):
        try:
            with urlopen(Request(url, headers={"User-Agent": "AgentPay-Nexus demo catalogue"}), timeout=15) as response:
                destination = urlsplit(response.geturl())
                if destination.scheme != "https" or destination.hostname != host:
                    raise ValueError(f"Unexpected redirect from {host}")
                return response.read()
        except (URLError, TimeoutError, OSError):
            if attempt == 3:
                raise
            sleep(1 + attempt)


def catalogue_row(product: dict) -> dict:
    identifier = f"product-dj-{int(product['id'])}"
    name = product["title"].strip()
    category = product["category"]
    price = Decimal(str(product["price"])).quantize(Decimal("0.01"))
    if not 1 <= len(name) <= 160 or not price.is_finite() or price <= 0:
        raise ValueError(f"Invalid title or price for {identifier}")
    description = product["description"].strip()
    if brand := product.get("brand"):
        description += f" Brand: {brand}."
    description += f" Category: {category.replace('-', ' ').title()}."
    return {
        "id": identifier,
        "name": name,
        "description": description,
        "category": category,
        "price": f"{price:.2f}",
        "stock": max(1, int(product["stock"])),
        "image_url": f"/catalogue/{identifier}.webp",
    }


def download_thumbnail(item: tuple[dict, str]):
    row, url = item
    path = IMAGES / f"{row['id']}.webp"
    if path.is_file():
        return
    image = fetch(url, "cdn.dummyjson.com")
    if image[:4] != b"RIFF" or image[8:12] != b"WEBP":
        raise ValueError(f"Invalid WebP thumbnail for {row['id']}")
    temporary = path.with_suffix(".tmp")
    temporary.write_bytes(image)
    temporary.replace(path)


def main():
    products = json.loads(fetch(SOURCE, "dummyjson.com"))["products"]
    imported = [(catalogue_row(product), product["thumbnail"]) for product in products
                if product["category"] not in EXCLUDED]
    imported.sort(key=lambda item: int(item[0]["id"].rsplit("-", 1)[1]))
    rows = [row for row, _ in imported]
    if not 150 <= len(rows) <= 200 or len({row["id"] for row in rows}) != len(rows):
        raise ValueError("Unexpected catalogue size or duplicate product IDs")
    IMAGES.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=8) as executor:
        list(executor.map(download_thumbnail, imported))

    size = 0
    for row in rows:
        path = IMAGES / f"{row['id']}.webp"
        if not path.is_file():
            raise ValueError(f"Missing thumbnail for {row['id']}")
        image = path.read_bytes()
        if image[:4] != b"RIFF" or image[8:12] != b"WEBP":
            raise ValueError(f"Invalid thumbnail for {row['id']}")
        size += len(image)
    if size >= MAX_IMAGE_BYTES:
        raise ValueError(f"Thumbnails exceed the 5 MB budget ({size} bytes)")
    CATALOGUE.parent.mkdir(parents=True, exist_ok=True)
    CATALOGUE.write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Imported {len(rows)} products, {len({row['category'] for row in rows})} categories, {size:,} image bytes.")


if __name__ == "__main__":
    main()
