"""Shared storefront state, persisted settings, and shopping-bag actions."""

import base64
import logging
from dataclasses import asdict, replace

import flet as ft

from catalog_api import fetch_products
from data import PRODUCTS, Product
from product_catalog_state import ProductCatalogActions
from services.product_images import ProductImagePicker
from storage import Storage
from store_settings import StoreSettings, settings_from
from theme_actions import ThemeSettingsActions

log = logging.getLogger(f"app.{__name__}")
AppStateContext = ft.create_context(None)
MAX_PRODUCT_IMAGE_BYTES = 512 * 1024
MAX_CUSTOM_IMAGE_BYTES = 2 * 1024 * 1024


@ft.observable
class AppState(ThemeSettingsActions, ProductCatalogActions):
    def __init__(self, storage: Storage, image_picker: ProductImagePicker):
        self._storage = storage
        self._image_picker = image_picker
        self._typing = False
        self.status = "loading"
        self.products: list[Product] = list(PRODUCTS)
        self.cart: dict[str, int] = {}
        self.settings = StoreSettings()
        self.theme_sync_status = "Using this device's saved design"
        self._theme_sync_task = None
        self._owner_password = ""
        self.product_drafts: dict[str, dict[str, object]] = {}
        self.new_product_ids: list[str] = []
        self.deleted_product_ids: list[str] = []
        self.owner_access_dialog_open = False
        self.owner_access_granted = False
        self.drawer_open_requested = False

    async def load(self) -> None:
        self.status = "loading"
        try:
            self.products = await fetch_products()
        except Exception:
            log.exception("couldn't load the backend catalog; using the built-in catalog")
            self.products = list(PRODUCTS)

        valid_ids = {product.id for product in self.products}
        try:
            loaded = await self._storage.load_cart()
            self.cart = {key: value for key, value in loaded.items() if key in valid_ids}
        except Exception:
            log.exception("couldn't load shopping bag")
            self.cart = {}

        try:
            saved = await self._storage.load_settings()
            self.settings = settings_from(saved, valid_ids)
        except Exception:
            log.exception("couldn't load storefront settings")
            self.settings = StoreSettings()
        await self.load_shared_theme(valid_ids)
        self.status = "ready"

    @property
    def item_count(self) -> int:
        return sum(self.cart.values())

    @property
    def subtotal_cents(self) -> int:
        prices = {product.id: product.price_cents for product in self.products}
        return sum(prices.get(product_id, 0) * quantity for product_id, quantity in self.cart.items())

    def product_image(self, product_id: str, fallback: str) -> str | bytes:
        saved_source = self.settings.product_images.get(product_id)
        if not saved_source:
            return fallback
        if saved_source.startswith("upload:"):
            try:
                return base64.b64decode(saved_source.removeprefix("upload:"), validate=True)
            except Exception:
                log.exception("couldn't decode saved product photo")
                return fallback
        return saved_source

    @property
    def typing(self) -> bool:
        return self._typing

    def set_typing(self, value: bool) -> None:
        self._typing = value

    def request_owner_access(self) -> None:
        self.owner_access_dialog_open = True

    def close_owner_access_dialog(self) -> None:
        self.owner_access_dialog_open = False

    def authorize_owner_access(self, password: str) -> None:
        self._owner_password = password
        self._reset_product_drafts()
        self.owner_access_dialog_open = False
        self.owner_access_granted = True
        self.drawer_open_requested = True

    def revoke_owner_access(self) -> None:
        self.owner_access_granted = False
        self.drawer_open_requested = False

    async def add_to_cart(self, product_id: str) -> None:
        product = next((item for item in self.products if item.id == product_id), None)
        if product is None or not product.in_stock:
            return
        cart = dict(self.cart)
        cart[product_id] = cart.get(product_id, 0) + 1
        self.cart = cart
        await self._save_cart()

    async def change_quantity(self, product_id: str, delta: int) -> None:
        cart = dict(self.cart)
        quantity = cart.get(product_id, 0) + delta
        if quantity <= 0:
            cart.pop(product_id, None)
        else:
            cart[product_id] = quantity
        self.cart = cart
        await self._save_cart()

    async def remove_from_cart(self, product_id: str) -> None:
        cart = dict(self.cart)
        cart.pop(product_id, None)
        self.cart = cart
        await self._save_cart()

    async def set_product_image_url(self, product_id: str, image_url: str) -> None:
        if not any(product.id == product_id for product in self.products):
            raise ValueError("That product could not be found.")
        image_url = image_url.strip()
        if not image_url.startswith("https://"):
            raise ValueError("Enter a secure HTTPS image URL.")
        await self._save_product_image(product_id, image_url)

    async def upload_product_image(self, product_id: str) -> bool:
        if not any(product.id == product_id for product in self.products):
            raise ValueError("That product could not be found.")
        photo = await self._image_picker.pick()
        if photo is None:
            return False
        if len(photo) > MAX_PRODUCT_IMAGE_BYTES:
            raise ValueError("Choose a photo under 512 KB. Try a smaller or compressed image.")

        images = self.settings.product_images
        existing = images.get(product_id, "")
        used_bytes = sum(
            len(base64.b64decode(source.removeprefix("upload:")))
            for source in images.values()
            if source.startswith("upload:")
        )
        previous_bytes = (
            len(base64.b64decode(existing.removeprefix("upload:")))
            if existing.startswith("upload:")
            else 0
        )
        if used_bytes - previous_bytes + len(photo) > MAX_CUSTOM_IMAGE_BYTES:
            raise ValueError("Custom photos use too much device storage. Replace or remove one first.")

        encoded = "upload:" + base64.b64encode(photo).decode("ascii")
        await self._save_product_image(product_id, encoded)
        return True

    async def reset_product_image(self, product_id: str) -> None:
        if not any(product.id == product_id for product in self.products):
            return
        if product_id in self.settings.product_images:
            images = dict(self.settings.product_images)
            images.pop(product_id, None)
            await self._save_product_images(images)

    async def _save_product_image(self, product_id: str, source: str) -> None:
        images = dict(self.settings.product_images)
        images[product_id] = source
        await self._save_product_images(images)

    async def _save_product_images(self, images: dict[str, str]) -> None:
        previous = self.settings
        self.settings = replace(self.settings, product_images=images)
        try:
            await self._storage.save_settings(asdict(self.settings))
        except Exception:
            self.settings = previous
            log.exception("couldn't persist product image settings")
            raise

    async def _save_cart(self) -> None:
        try:
            await self._storage.save_cart(self.cart)
        except Exception:
            log.exception("couldn't save shopping bag")
