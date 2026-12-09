"""Product detail screen."""

import flet as ft

import theme
from components.feedback import show_message
from components.screen import Screen
from data import format_price
from state import AppStateContext


@ft.component
def ProductScreen():
    product_id = ft.use_route_params()["id"]
    state = ft.use_context(AppStateContext)
    product = next((item for item in state.products if item.id == product_id), None)

    if product is None:
        return Screen("Piece not found", ft.Text("This piece is no longer in the collection.", color=theme.MUTED))

    async def add_to_bag():
        await state.add_to_cart(product.id)
        show_message(f"{product.name} added to your bag")

    body = ft.ListView(
        expand=True,
        spacing=theme.Space.L,
        padding=ft.Padding.only(bottom=theme.Space.XXL),
        controls=[
            ft.Container(
                aspect_ratio=theme.PRODUCT_IMAGE_RATIO,
                bgcolor=theme.SOFT,
                clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                content=ft.Image(src=state.product_image(product.id, product.image), fit=ft.BoxFit.COVER, expand=True),
            ),
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.START,
                controls=[
                    ft.Text(product.name, size=theme.Text.HERO_SIZE, color=theme.INK, weight=ft.FontWeight.W_600, expand=True),
                    ft.Text(format_price(product.price_cents), theme_style=theme.Text.TITLE, color=theme.INK),
                ],
            ),
            *(
                [
                    ft.Container(
                        padding=ft.Padding.symmetric(horizontal=theme.Space.S, vertical=theme.Space.XS),
                        bgcolor=theme.ACCENT,
                        border_radius=theme.Radius.S,
                        content=ft.Text(product.badge, theme_style=theme.Text.LABEL, color=theme.INK),
                    )
                ]
                if product.badge
                else []
            ),
            ft.Text(product.tagline, theme_style=theme.Text.TITLE, color=theme.MUTED),
            ft.Text(product.description, theme_style=theme.Text.BODY, color=theme.INK),
            *(
                [ft.Text(f"Available options: {', '.join(product.variants)}", theme_style=theme.Text.BODY, color=theme.INK)]
                if product.variants
                else []
            ),
            *(
                [ft.Text("Sold out", theme_style=theme.Text.TITLE, color=ft.Colors.ERROR)]
                if not product.in_stock
                else []
            ),
            ft.Divider(color=theme.LINE),
            ft.Row(
                spacing=theme.Space.M,
                controls=[
                    ft.Icon(ft.Icons.LOCAL_SHIPPING_OUTLINED, color=theme.MUTED),
                    ft.Text("Complimentary shipping on orders over $75", theme_style=theme.Text.LABEL, color=theme.MUTED),
                ],
            ),
            ft.FilledButton(
                content=ft.Text("Add to bag"),
                icon=ft.Icons.SHOPPING_BAG,
                on_click=add_to_bag,
                disabled=not product.in_stock,
                style=ft.ButtonStyle(bgcolor=ft.Colors.PRIMARY, color=ft.Colors.ON_PRIMARY),
            ),
        ],
    )
    return Screen(product.name, body)
