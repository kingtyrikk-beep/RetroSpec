"""Controls for the storefront-wide visual design system."""

import flet as ft

import theme
from state import AppStateContext


@ft.component
def ThemeDesignControls():
    state = ft.use_context(AppStateContext)
    settings = state.settings

    def change_handler(field: str):
        async def change(event):
            value = event.control.value
            if field == "button_radius":
                value = int(value)
            await state.update_settings(**{field: value})

        return change

    def options(values: dict[str, str]):
        return [ft.DropdownOption(key=key, text=label) for key, label in values.items()]

    return ft.Column(
        spacing=theme.Space.M,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        controls=[
            ft.Text("Design & Layout", theme_style=theme.Text.TITLE, color=theme.INK),
            ft.Dropdown(
                label="Site font",
                value=settings.font_family,
                options=options(
                    {
                        "Roboto": "Roboto · modern sans",
                        "Lora": "Lora · editorial serif",
                        "Roboto Mono": "Roboto Mono · monospace",
                        "Playfair Display": "Playfair Display · display serif",
                        "Oswald": "Oswald · bold display",
                    }
                ),
                on_select=change_handler("font_family"),
            ),
            ft.Dropdown(
                label="Page background",
                value=settings.background_color,
                options=options(
                    {
                        "warm": "Warm paper",
                        "white": "White",
                        "sage": "Soft sage",
                        "sand": "Sand",
                        "charcoal": "Charcoal",
                    }
                ),
                on_select=change_handler("background_color"),
            ),
            ft.Dropdown(
                label="Card & container surface",
                value=settings.surface_color,
                options=options(
                    {"porcelain": "Porcelain", "linen": "Linen", "sage": "Sage"}
                ),
                on_select=change_handler("surface_color"),
            ),
            ft.Dropdown(
                label="Surface tint",
                value=settings.surface_tint,
                options=options(
                    {
                        "blue": "Ocean blue",
                        "green": "Forest green",
                        "purple": "Royal purple",
                        "orange": "Sunset orange",
                        "pink": "Rose pink",
                    }
                ),
                on_select=change_handler("surface_tint"),
            ),
            ft.Dropdown(
                label="Background treatment",
                value=settings.background_style,
                options=options(
                    {
                        "solid": "Solid color",
                        "gradient": "Soft gradient",
                        "image": "Background image",
                    }
                ),
                on_select=change_handler("background_style"),
            ),
            ft.TextField(
                label="Background image URL (HTTPS)",
                value=settings.background_image_url,
                hint_text="https://…",
                key="theme-background-image",
                on_change=change_handler("background_image_url"),
                on_focus=lambda: state.set_typing(True),
                on_blur=lambda: state.set_typing(False),
            ),
            ft.Dropdown(
                label="Button corner radius",
                value=str(settings.button_radius),
                options=[
                    ft.DropdownOption(key=str(radius), text=f"{radius} px")
                    for radius in sorted(theme.BUTTON_RADII)
                ],
                on_select=change_handler("button_radius"),
            ),
            ft.Switch(
                label="Card shadows",
                value=settings.card_shadow,
                on_change=change_handler("card_shadow"),
            ),
            ft.Switch(
                label="Card borders",
                value=settings.card_border,
                on_change=change_handler("card_border"),
            ),
            ft.Text(
                state.theme_sync_status,
                theme_style=theme.Text.LABEL,
                color=theme.MUTED,
            ),
        ],
    )
