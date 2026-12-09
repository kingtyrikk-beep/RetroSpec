"""Local persistence for shopping bag and storefront appearance settings."""

import json
import logging

import flet as ft

log = logging.getLogger(f"app.{__name__}")
PREFIX = "quiet-store."
SCHEMA_VERSION = 1


class Storage:
    def __init__(self):
        self.prefs = ft.SharedPreferences()

    async def load_cart(self) -> dict[str, int]:
        version = await self.prefs.get(PREFIX + "version")
        if version is None:
            await self.prefs.set(PREFIX + "version", SCHEMA_VERSION)
        elif int(version) < SCHEMA_VERSION:
            log.info("migrating shopping bag data")
            await self.prefs.set(PREFIX + "version", SCHEMA_VERSION)

        raw = await self.prefs.get(PREFIX + "cart")
        if not raw:
            return {}
        parsed = json.loads(raw)
        return {
            str(product_id): max(1, int(quantity))
            for product_id, quantity in parsed.items()
            if int(quantity) > 0
        }

    async def save_cart(self, cart: dict[str, int]) -> None:
        await self.prefs.set(PREFIX + "cart", json.dumps(cart))

    async def load_settings(self) -> dict[str, object]:
        raw = await self.prefs.get(PREFIX + "settings")
        return json.loads(raw) if raw else {}

    async def save_settings(self, settings: dict[str, object]) -> None:
        await self.prefs.set(PREFIX + "settings", json.dumps(settings))
