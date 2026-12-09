"""Owner-only product draft editing and catalog persistence."""

import logging
import uuid
from dataclasses import asdict, replace

from catalog_api import save_products
from data import Product

log = logging.getLogger(f"app.{__name__}")


class ProductCatalogActions:
    def _reset_product_drafts(self) -> None:
        self.product_drafts = {
            product.id: draft_from_product(product, self.settings.product_images.get(product.id, ""))
            for product in self.products
        }
        self.new_product_ids = []
        self.deleted_product_ids = []

    def update_product_draft(self, product_id: str, field_name: str, value: object) -> None:
        allowed = {"name", "price", "description", "category", "badge", "variants", "in_stock", "image_url"}
        if field_name not in allowed or product_id not in self.product_drafts:
            return
        draft = dict(self.product_drafts[product_id])
        draft[field_name] = value
        drafts = dict(self.product_drafts)
        drafts[product_id] = draft
        self.product_drafts = drafts

    def add_new_product_draft(self) -> None:
        product_id = f"new-{uuid.uuid4().hex[:12]}"
        drafts = dict(self.product_drafts)
        drafts[product_id] = {
            "name": "", "price": "0.00", "description": "", "category": "",
            "badge": "", "variants": "", "in_stock": True, "image_url": "",
        }
        self.product_drafts = drafts
        self.new_product_ids = [*self.new_product_ids, product_id]

    def delete_product_draft(self, product_id: str) -> None:
        drafts = dict(self.product_drafts)
        drafts.pop(product_id, None)
        self.product_drafts = drafts
        if product_id in self.new_product_ids:
            self.new_product_ids = [item for item in self.new_product_ids if item != product_id]
        elif any(product.id == product_id for product in self.products):
            self.deleted_product_ids = [*self.deleted_product_ids, product_id]

    async def save_product_catalog(self) -> None:
        if not self._owner_password:
            raise ValueError("Unlock Owner Access before saving products.")

        deleted_ids = set(self.deleted_product_ids)
        existing = {product.id: product for product in self.products}
        updated_products: list[Product] = []
        images = dict(self.settings.product_images)

        for product_id in [product.id for product in self.products if product.id not in deleted_ids]:
            current = existing[product_id]
            draft = self.product_drafts.get(product_id)
            if draft is None:
                updated_products.append(current)
                continue
            updated_products.append(product_from_draft(current, draft, images.get(product_id, "")))
            if str(draft.get("image_url", "")).strip():
                images.pop(product_id, None)

        for product_id in self.new_product_ids:
            draft = self.product_drafts.get(product_id)
            if draft is not None:
                updated_products.append(product_from_draft(None, draft, "", product_id=product_id))
        for product_id in deleted_ids:
            images.pop(product_id, None)

        previous_products, previous_cart, previous_settings = self.products, self.cart, self.settings
        self.products = updated_products
        valid_ids = {product.id for product in updated_products if product.in_stock}
        self.cart = {key: qty for key, qty in self.cart.items() if key in valid_ids}
        self.settings = replace(self.settings, product_images=images)
        try:
            saved_products = await save_products(self._owner_password, updated_products)
            self.products = saved_products
            saved_ids = {product.id for product in saved_products if product.in_stock}
            self.cart = {key: qty for key, qty in self.cart.items() if key in saved_ids}
        except Exception:
            self.products, self.cart, self.settings = previous_products, previous_cart, previous_settings
            raise

        self.product_drafts = {
            product.id: draft_from_product(product, self.settings.product_images.get(product.id, ""))
            for product in self.products
        }
        self.new_product_ids = []
        self.deleted_product_ids = []
        try:
            await self._storage.save_settings(asdict(self.settings))
            await self._storage.save_cart(self.cart)
        except Exception:
            log.exception("couldn't persist local catalog-related settings")


def draft_from_product(product: Product, image_override: str = "") -> dict[str, object]:
    image_url = image_override if image_override.startswith("https://") else "" if image_override.startswith("upload:") else product.image
    return {
        "name": product.name,
        "price": f"{product.price_cents / 100:.2f}",
        "description": product.description,
        "category": product.category,
        "badge": product.badge,
        "variants": ", ".join(product.variants),
        "in_stock": product.in_stock,
        "image_url": image_url,
    }


def product_from_draft(
    current: Product | None,
    draft: dict[str, object],
    image_override: str = "",
    *,
    product_id: str | None = None,
) -> Product:
    name = str(draft.get("name", "")).strip()
    if not name:
        raise ValueError("Enter a name for every product.")
    try:
        price_cents = int(round(float(str(draft.get("price", ""))) * 100))
    except (TypeError, ValueError, OverflowError):
        raise ValueError(f"Enter a valid price for {name}.") from None
    if price_cents < 0:
        raise ValueError("Price cannot be negative.")

    submitted_image = str(draft.get("image_url", "")).strip()
    prior_image = image_override if image_override.startswith("https://") else current.image if current else ""
    image = submitted_image or prior_image
    if current and submitted_image and submitted_image != prior_image and not submitted_image.startswith("https://"):
        raise ValueError("A new image URL must use HTTPS.")
    if current is None and not image.startswith("https://"):
        raise ValueError("Add a secure HTTPS image URL for each new product.")

    variants = tuple(part.strip() for part in str(draft.get("variants", "")).split(",") if part.strip())
    return Product(
        id=current.id if current else str(product_id),
        name=name,
        category=str(draft.get("category", "")).strip() or (current.category if current else "Products"),
        price_cents=price_cents,
        tagline=current.tagline if current else "A considered everyday essential.",
        description=str(draft.get("description", "")).strip(),
        image=image,
        badge=str(draft.get("badge", "")).strip(),
        variants=variants,
        in_stock=bool(draft.get("in_stock", True)),
    )
