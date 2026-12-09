"""Validated settings for the storefront's visual design."""

from dataclasses import dataclass, field

import theme


@dataclass(frozen=True)
class StoreSettings:
    theme_mode: str = "light"
    seed_color: str = "blue"
    store_title: str = "RUGTY"
    banner_text: str = "New Season Essentials — Free Shipping"
    hero_heading: str = "Objects for slower living."
    hero_subheading: str = "Considered essentials for home, bath, and everyday rituals."
    product_images: dict[str, str] = field(default_factory=dict)
    font_family: str = "Roboto"
    background_color: str = "warm"
    surface_color: str = "porcelain"
    surface_tint: str = "blue"
    background_style: str = "solid"
    background_image_url: str = ""
    button_radius: int = 14
    card_shadow: bool = False
    card_border: bool = True


THEME_FIELDS = (
    "theme_mode",
    "seed_color",
    "store_title",
    "banner_text",
    "hero_heading",
    "hero_subheading",
    "font_family",
    "background_color",
    "surface_color",
    "surface_tint",
    "background_style",
    "background_image_url",
    "button_radius",
    "card_shadow",
    "card_border",
)


def theme_values(settings: StoreSettings) -> dict[str, object]:
    return {name: getattr(settings, name) for name in THEME_FIELDS}


def settings_from(
    saved: dict[str, object],
    valid_product_ids: set[str] | None = None,
    defaults: StoreSettings | None = None,
) -> StoreSettings:
    base = defaults or StoreSettings()
    if valid_product_ids is None:
        from data import PRODUCTS

        valid_product_ids = {product.id for product in PRODUCTS}

    raw_images = saved.get("product_images", base.product_images)
    images = (
        {
            product_id: source
            for product_id, source in raw_images.items()
            if product_id in valid_product_ids and isinstance(source, str)
        }
        if isinstance(raw_images, dict)
        else base.product_images
    )

    values: dict[str, object] = {}
    for name in THEME_FIELDS:
        candidate = saved.get(name, getattr(base, name))
        if isinstance(candidate, type(getattr(base, name))):
            values[name] = candidate
        else:
            values[name] = getattr(base, name)

    if values["theme_mode"] not in ("light", "dark"):
        values["theme_mode"] = base.theme_mode
    if values["seed_color"] not in theme.COLOR_SEEDS:
        values["seed_color"] = base.seed_color
    if values["font_family"] not in theme.FONT_FAMILIES:
        values["font_family"] = base.font_family
    if values["background_color"] not in theme.BACKGROUND_COLORS:
        values["background_color"] = base.background_color
    if values["surface_color"] not in theme.SURFACE_COLORS:
        values["surface_color"] = base.surface_color
    if values["surface_tint"] not in theme.COLOR_SEEDS:
        values["surface_tint"] = base.surface_tint
    if values["background_style"] not in theme.BACKGROUND_STYLES:
        values["background_style"] = base.background_style
    if values["store_title"] == "MY BRAND STORE":
        values["store_title"] = base.store_title
    if values["button_radius"] not in theme.BUTTON_RADII:
        values["button_radius"] = base.button_radius

    return StoreSettings(**values, product_images=images)
