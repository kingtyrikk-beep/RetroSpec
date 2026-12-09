"""Local and shared persistence actions for visual settings."""

import asyncio
import logging
from dataclasses import asdict, replace

import theme
from store_settings import StoreSettings, settings_from, theme_values
from theme_api import fetch_shared_theme, save_shared_theme

log = logging.getLogger(f"app.{__name__}")


class ThemeSettingsActions:
    async def load_shared_theme(self, valid_product_ids: set[str]) -> None:
        try:
            shared = await fetch_shared_theme()
            if shared:
                self.settings = settings_from(shared, valid_product_ids, self.settings)
                await self._storage.save_settings(asdict(self.settings))
                self.theme_sync_status = "Shared design loaded"
            else:
                self.theme_sync_status = "Using this device's saved design"
        except Exception:
            log.info("shared theme settings unavailable; using local settings", exc_info=True)
            self.theme_sync_status = "Shared design unavailable — using this device's saved design"

    async def update_settings(self, **changes: object) -> None:
        allowed = set(theme_values(StoreSettings()))
        changes = {key: value for key, value in changes.items() if key in allowed}
        if not changes:
            return

        if "button_radius" in changes:
            try:
                changes["button_radius"] = int(changes["button_radius"])
            except (TypeError, ValueError):
                return

        current = self.settings
        candidate = settings_from(changes, defaults=current)
        normalized = {
            name: getattr(candidate, name)
            for name in changes
        }
        if "theme_mode" in normalized and normalized["theme_mode"] not in ("light", "dark"):
            return
        if "seed_color" in normalized and normalized["seed_color"] not in theme.COLOR_SEEDS:
            return
        if "font_family" in normalized and normalized["font_family"] not in theme.FONT_FAMILIES:
            return
        if "background_color" in normalized and normalized["background_color"] not in theme.BACKGROUND_COLORS:
            return
        if "surface_color" in normalized and normalized["surface_color"] not in theme.SURFACE_COLORS:
            return
        if "surface_tint" in normalized and normalized["surface_tint"] not in theme.COLOR_SEEDS:
            return
        if "background_style" in normalized and normalized["background_style"] not in theme.BACKGROUND_STYLES:
            return
        if "button_radius" in normalized and normalized["button_radius"] not in theme.BUTTON_RADII:
            return

        self.settings = replace(self.settings, **normalized)
        try:
            await self._storage.save_settings(asdict(self.settings))
        except Exception:
            log.exception("couldn't save storefront theme settings locally")

        if self._owner_password:
            self.theme_sync_status = "Saving design to all visitors…"
            self._schedule_theme_sync()
        else:
            self.theme_sync_status = "Saved on this device — unlock Owner Access to publish globally"

    def _schedule_theme_sync(self) -> None:
        task = getattr(self, "_theme_sync_task", None)
        if task is not None and not task.done():
            task.cancel()
        self._theme_sync_task = asyncio.create_task(self._sync_theme_after_pause())

    async def _sync_theme_after_pause(self) -> None:
        try:
            await asyncio.sleep(0.55)
            image_url = self.settings.background_image_url
            if image_url and not image_url.startswith("https://"):
                self.theme_sync_status = "Finish the image URL with HTTPS before publishing"
                return
            await save_shared_theme(self._owner_password, theme_values(self.settings))
        except asyncio.CancelledError:
            return
        except Exception:
            log.exception("couldn't publish storefront theme settings")
            self.theme_sync_status = "Saved locally; shared design sync failed"
        else:
            self.theme_sync_status = "Design saved for all visitors"
