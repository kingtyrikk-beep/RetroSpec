"""Shared theme settings API for the storefront."""

import httpx2 as httpx

THEME_SETTINGS_ENDPOINT = "https://tyrikbrathwaite.pythonanywhere.com/theme.json"


def _extract_theme(payload: object) -> dict[str, object]:
    if not isinstance(payload, dict):
        raise ValueError("The theme endpoint must return a JSON object.")
    settings = payload.get("theme", payload.get("settings", payload))
    if not isinstance(settings, dict):
        raise ValueError("The theme response must contain a theme object.")
    return {str(key): value for key, value in settings.items()}


async def fetch_shared_theme() -> dict[str, object]:
    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.get(THEME_SETTINGS_ENDPOINT)
        response.raise_for_status()
        return _extract_theme(response.json())


async def save_shared_theme(password: str, settings: dict[str, object]) -> None:
    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.post(
            THEME_SETTINGS_ENDPOINT,
            json={"password": password, "theme": settings},
        )
        response.raise_for_status()
        result = response.json()
    if isinstance(result, dict) and (result.get("saved") is False or result.get("success") is False):
        raise RuntimeError("The theme backend did not confirm the design save.")
