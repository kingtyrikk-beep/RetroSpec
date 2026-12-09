"""Design tokens and global visual theme builders for the storefront."""

import flet as ft

COLOR_SEEDS = {
    "blue": ft.Colors.BLUE,
    "green": ft.Colors.GREEN,
    "purple": ft.Colors.PURPLE,
    "orange": ft.Colors.ORANGE,
    "pink": ft.Colors.PINK,
}

FONT_FAMILIES = {
    "Roboto": "Roboto",
    "Lora": "Lora",
    "Roboto Mono": "Roboto Mono",
    "Playfair Display": "Playfair Display",
    "Oswald": "Oswald",
}
GOOGLE_FONTS = {
    "Roboto": "https://raw.githubusercontent.com/google/fonts/main/ofl/roboto/Roboto%5Bwdth%2Cwght%5D.ttf",
    "Lora": "https://raw.githubusercontent.com/google/fonts/main/ofl/lora/Lora%5Bwght%5D.ttf",
    "Roboto Mono": "https://raw.githubusercontent.com/google/fonts/main/ofl/robotomono/RobotoMono%5Bwght%5D.ttf",
    "Playfair Display": "https://raw.githubusercontent.com/google/fonts/main/ofl/playfairdisplay/PlayfairDisplay%5Bwght%5D.ttf",
    "Oswald": "https://raw.githubusercontent.com/google/fonts/main/ofl/oswald/Oswald%5Bwght%5D.ttf",
}

BACKGROUND_COLORS = {"warm", "white", "sage", "sand", "charcoal"}
SURFACE_COLORS = {"porcelain", "linen", "sage"}
BACKGROUND_STYLES = {"solid", "gradient", "image"}
BUTTON_RADII = {8, 14, 20, 28}

INK = ft.Colors.ON_SURFACE
MUTED = ft.Colors.ON_SURFACE_VARIANT
PAPER = ft.Colors.SURFACE
WHITE = ft.Colors.SURFACE
SOFT = ft.Colors.SURFACE_CONTAINER_LOW
LINE = ft.Colors.OUTLINE_VARIANT
ACCENT = ft.Colors.SECONDARY_CONTAINER
WARM = ft.Colors.TERTIARY_CONTAINER

# Palette values stay here so screens use semantic roles rather than raw colors.
_BG_PALETTES = {
    "warm": ("#F7F6F1", "#181A17"),
    "white": ("#FFFFFF", "#161715"),
    "sage": ("#E7ECE6", "#18201A"),
    "sand": ("#EEE9DF", "#211E19"),
    "charcoal": ("#242622", "#171815"),
}
_SURFACE_PALETTES = {
    "porcelain": ("#FFFFFF", "#232521", "#F2F1EC", "#2C2E29"),
    "linen": ("#F1EEE7", "#292923", "#E8E4DA", "#33332D"),
    "sage": ("#E8EEE7", "#242B25", "#DCE5DC", "#2E3730"),
}
_GRADIENT_ENDS = {
    "warm": "#E6E9E1",
    "white": "#EEF1ED",
    "sage": "#D7E2D9",
    "sand": "#E7DDCD",
    "charcoal": "#343732",
}


class Space:
    XS = 4
    S = 8
    M = 12
    L = 16
    XL = 24
    XXL = 32
    XXXL = 44


class Radius:
    S = 8
    M = 14
    L = 22
    PILL = 999


class Text:
    DISPLAY = ft.TextThemeStyle.DISPLAY_SMALL
    HEADLINE = ft.TextThemeStyle.HEADLINE_MEDIUM
    TITLE = ft.TextThemeStyle.TITLE_MEDIUM
    BODY = ft.TextThemeStyle.BODY_MEDIUM
    LABEL = ft.TextThemeStyle.LABEL_MEDIUM
    HERO_SIZE = 32
    PRICE_SIZE = 18
    SMALL_SIZE = 12


BORDER_WIDTH = 1
THUMBNAIL_WIDTH = 76
THUMBNAIL_HEIGHT = 96
PRODUCT_IMAGE_RATIO = 0.8
PRODUCT_CARD_IMAGE_RATIO = 1.0
PRODUCT_TILE_RATIO = 0.66
HOVER_SCALE = 1.035
HOVER_DURATION_MS = 220
MAX_CONTENT_WIDTH = 980
COMPACT_BREAKPOINT = 680


def background_color(name: str, is_dark: bool) -> str:
    palette = _BG_PALETTES.get(name, _BG_PALETTES["warm"])
    return palette[1 if is_dark else 0]


def _surface_roles(surface_name: str, is_dark: bool, background_name: str):
    surface, dark_surface, low, dark_low = _SURFACE_PALETTES.get(
        surface_name, _SURFACE_PALETTES["porcelain"]
    )
    use_dark_surface = is_dark
    surface_value = dark_surface if use_dark_surface else surface
    low_value = dark_low if use_dark_surface else low
    page_is_dark = is_dark or background_name == "charcoal"
    on_surface = "#F3F1EA" if page_is_dark else "#28332C"
    on_surface_variant = "#B4B9B1" if page_is_dark else "#788179"
    outline = "#454840" if page_is_dark else "#DDE0D8"
    container = dark_low if use_dark_surface else low
    return surface_value, low_value, container, on_surface, on_surface_variant, outline


def _build_theme(
    seed_color: str,
    *,
    font_family: str,
    background_name: str,
    surface_name: str,
    surface_tint: str,
    button_radius: int,
    card_shadow: bool,
    is_dark: bool,
) -> ft.Theme:
    background = background_color(background_name, is_dark)
    surface, low_surface, container, on_surface, on_surface_variant, outline = _surface_roles(
        surface_name, is_dark, background_name
    )
    border_shape = ft.RoundedRectangleBorder(radius=ft.BorderRadius.all(button_radius))
    shadow_color = ft.Colors.with_opacity(0.18, ft.Colors.BLACK)
    return ft.Theme(
        color_scheme_seed=COLOR_SEEDS.get(seed_color, COLOR_SEEDS["blue"]),
        font_family=FONT_FAMILIES.get(font_family, "Roboto"),
        color_scheme=ft.ColorScheme(
            surface=surface,
            on_surface=on_surface,
            on_surface_variant=on_surface_variant,
            surface_tint=COLOR_SEEDS.get(surface_tint, COLOR_SEEDS["blue"]),
            surface_container=container,
            surface_container_low=low_surface,
            outline=outline,
            outline_variant=outline,
        ),
        canvas_color=background,
        scaffold_bgcolor=background,
        card_bgcolor=surface,
        card_theme=ft.CardTheme(
            color=surface,
            elevation=8 if card_shadow else 0,
            shadow_color=shadow_color,
            shape=border_shape,
        ),
        filled_button_theme=ft.FilledButtonTheme(
            style=ft.ButtonStyle(shape=border_shape)
        ),
        outlined_button_theme=ft.OutlinedButtonTheme(
            style=ft.ButtonStyle(shape=border_shape)
        ),
        text_button_theme=ft.TextButtonTheme(
            style=ft.ButtonStyle(shape=border_shape)
        ),
    )


def build_theme(
    seed_color: str = "blue",
    *,
    font_family: str = "Roboto",
    background_name: str = "warm",
    surface_name: str = "porcelain",
    surface_tint: str = "blue",
    button_radius: int = 14,
    card_shadow: bool = False,
) -> ft.Theme:
    return _build_theme(
        seed_color,
        font_family=font_family,
        background_name=background_name,
        surface_name=surface_name,
        surface_tint=surface_tint,
        button_radius=button_radius,
        card_shadow=card_shadow,
        is_dark=False,
    )


def build_dark_theme(
    seed_color: str = "blue",
    *,
    font_family: str = "Roboto",
    background_name: str = "warm",
    surface_name: str = "porcelain",
    surface_tint: str = "blue",
    button_radius: int = 14,
    card_shadow: bool = False,
) -> ft.Theme:
    return _build_theme(
        seed_color,
        font_family=font_family,
        background_name=background_name,
        surface_name=surface_name,
        surface_tint=surface_tint,
        button_radius=button_radius,
        card_shadow=card_shadow,
        is_dark=True,
    )


def has_background_decoration(settings) -> bool:
    return settings.background_style == "gradient" or (
        settings.background_style == "image"
        and settings.background_image_url.startswith("https://")
    )


def page_background(settings) -> str:
    if has_background_decoration(settings):
        return ft.Colors.TRANSPARENT
    return background_color(settings.background_color, settings.theme_mode == "dark")


def background_decoration(settings) -> ft.BoxDecoration | None:
    is_dark = settings.theme_mode == "dark"
    base = background_color(settings.background_color, is_dark)
    if settings.background_style == "gradient":
        return ft.BoxDecoration(
            gradient=ft.LinearGradient(
                begin=ft.Alignment.TOP_LEFT,
                end=ft.Alignment.BOTTOM_RIGHT,
                colors=[base, _GRADIENT_ENDS.get(settings.background_color, _GRADIENT_ENDS["warm"])],
            )
        )
    if settings.background_style == "image" and settings.background_image_url.startswith("https://"):
        return ft.BoxDecoration(
            bgcolor=base,
            image=ft.DecorationImage(
                src=settings.background_image_url,
                fit=ft.BoxFit.COVER,
                opacity=0.14,
            ),
        )
    return None
