"""Product catalog API for the storefront's trusted backend."""

import re

import httpx2 as httpx

from data import PRODUCTS, Product

GET_PRODUCTS_ENDPOINT = "https://tyrikbrathwaite.pythonanywhere.com/get-products"
SAVE_PRODUCTS_ENDPOINT = "https://tyrikbrathwaite.pythonanywhere.com/save-products"


def _slug(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "product"


def _parse_products(payload: object) -> list[Product]:
    records = payload.get("products") if isinstance(payload, dict) else payload
    if not isinstance(records, list):
        raise ValueError("The catalog response must contain a products list.")

    seeds_by_id = {product.id: product for product in PRODUCTS}
    seeds_by_name = {product.name.casefold(): product for product in PRODUCTS}
    products: list[Product] = []
    seen_ids: set[str] = set()

    for record in records:
        if not isinstance(record, dict):
            continue
        name = record.get("name")
        image = record.get("image")
        price_cents = record.get("price_cents")
        if (
            not isinstance(name, str)
            or not name.strip()
            or not isinstance(image, str)
            or not image.strip()
            or isinstance(price_cents, bool)
            or not isinstance(price_cents, (int, float))
            or price_cents < 0
        ):
            continue

        raw_id = record.get("id")
        seed = seeds_by_id.get(str(raw_id)) if raw_id is not None else None
        seed = seed or seeds_by_name.get(name.strip().casefold())
        product_id = str(raw_id).strip() if raw_id is not None else (seed.id if seed else _slug(name))
        if not product_id or product_id in seen_ids:
            continue
        seen_ids.add(product_id)
        raw_variants = record.get("variants", seed.variants if seed else ())
        if isinstance(raw_variants, str):
            variants = tuple(part.strip() for part in raw_variants.split(",") if part.strip())
        elif isinstance(raw_variants, list):
            variants = tuple(part.strip() for part in raw_variants if isinstance(part, str) and part.strip())
        else:
            variants = seed.variants if seed else ()
        products.append(
            Product(
                id=product_id,
                name=name.strip(),
                category=(
                    record.get("category")
                    if isinstance(record.get("category"), str) and record.get("category").strip()
                    else seed.category if seed else "Home"
                ),
                price_cents=int(price_cents),
                tagline=(
                    record.get("tagline")
                    if isinstance(record.get("tagline"), str)
                    else seed.tagline if seed else "A considered everyday essential."
                ),
                description=(
                    record.get("description")
                    if isinstance(record.get("description"), str)
                    else seed.description if seed else "A thoughtfully selected piece for everyday living."
                ),
                image=image.strip(),
                badge=(
                    record.get("badge")
                    if isinstance(record.get("badge"), str)
                    else seed.badge if seed else ""
                ),
                variants=variants,
                in_stock=(
                    record.get("in_stock")
                    if isinstance(record.get("in_stock"), bool)
                    else seed.in_stock if seed else True
                ),
            )
        )
    if records and not products:
        raise ValueError("The catalog response did not contain any valid products.")
    return products


async def fetch_products() -> list[Product]:
    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.get(GET_PRODUCTS_ENDPOINT)
        response.raise_for_status()
        return _parse_products(response.json())


async def save_products(password: str, products: list[Product]) -> list[Product]:
    payload = {
        "password": password,
        "products": [
            {
                "id": product.id,
                "name": product.name,
                "price_cents": product.price_cents,
                "description": product.description,
                "category": product.category,
                "badge": product.badge,
                "variants": list(product.variants),
                "in_stock": product.in_stock,
                "image": product.image,
            }
            for product in products
        ],
    }
    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.post(SAVE_PRODUCTS_ENDPOINT, json=payload)
        response.raise_for_status()
        result = response.json()
        if not isinstance(result, dict) or result.get("saved") is not True:
            raise RuntimeError("The product backend did not confirm that the catalog was saved.")
        saved_catalog = result.get("products")
        if isinstance(saved_catalog, list):
            return _parse_products(result)
    return products
