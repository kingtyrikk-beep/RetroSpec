"""Shopping bag and quantity controls."""

import flet as ft
import logging

import theme
from checkout import CHECKOUT_SESSION_ENDPOINT, create_checkout_session
from components.feedback import show_message
from components.screen import Screen
from data import Product, format_price
from state import AppStateContext

log = logging.getLogger(f"app.{__name__}")


@ft.component
def CartScreen():
    state = ft.use_context(AppStateContext)
    page = ft.context.page
    items = [
        (product, state.cart[product.id])
        for product in state.products
        if state.cart.get(product.id, 0) > 0
    ]

    async def begin_checkout():
        if not CHECKOUT_SESSION_ENDPOINT:
            show_message("Stripe checkout needs a backend endpoint. Configure it in src/checkout.py.")
            return

        items_for_checkout = [
            {"name": product.name, "qty": quantity}
            for product, quantity in items
        ]
        try:
            checkout_url = await create_checkout_session(items_for_checkout)
            await ft.UrlLauncher().launch_url(
                checkout_url,
                mode=ft.LaunchMode.EXTERNAL_APPLICATION,
                web_only_window_name="_self",
            )
        except Exception as error:
            log.exception("couldn't start Stripe Checkout")
            detail = " ".join(str(error).split())[:180]
            if not detail or "fetch" in detail.lower():
                detail = "The browser could not reach the checkout server (check that the route is live and allows CORS)."
            show_message(f"Checkout failed: {detail}")

    if state.status == "loading":
        body = ft.Container(expand=True, alignment=ft.Alignment.CENTER, content=ft.ProgressRing(color=ft.Colors.PRIMARY))
    elif not items:
        body = ft.Container(
            expand=True,
            alignment=ft.Alignment.CENTER,
            content=ft.Column(
                tight=True,
                spacing=theme.Space.M,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Icon(ft.Icons.SHOPPING_BAG_OUTLINED, size=theme.Space.XXXL, color=theme.MUTED),
                    ft.Text("Your bag is taking a little rest.", theme_style=theme.Text.TITLE, color=theme.INK),
                    ft.Text("When something feels right, it will be here.", theme_style=theme.Text.BODY, color=theme.MUTED, text_align=ft.TextAlign.CENTER),
                    ft.OutlinedButton(content=ft.Text("Explore the collection"), on_click=lambda: page.navigate("/")),
                ],
            ),
        )
    else:
        body = ft.Column(
            expand=True,
            spacing=theme.Space.L,
            controls=[
                ft.Text(f"{state.item_count} thoughtfully chosen piece{'s' if state.item_count != 1 else ''}", theme_style=theme.Text.BODY, color=theme.MUTED),
                ft.ListView(
                    expand=True,
                    spacing=theme.Space.M,
                    controls=[CartRow(product, quantity, key=product.id) for product, quantity in items],
                ),
                ft.Divider(color=theme.LINE),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text("Subtotal", theme_style=theme.Text.TITLE, color=theme.INK),
                        ft.Text(format_price(state.subtotal_cents), theme_style=theme.Text.TITLE, color=theme.INK),
                    ],
                ),
                ft.Text("Shipping and taxes are calculated at checkout.", theme_style=theme.Text.LABEL, color=theme.MUTED),
                ft.FilledButton(
                    content=ft.Text("Continue to checkout"),
                    icon=ft.Icons.ARROW_FORWARD,
                    on_click=begin_checkout,
                    style=ft.ButtonStyle(bgcolor=ft.Colors.PRIMARY, color=ft.Colors.ON_PRIMARY),
                ),
            ],
        )

    return Screen("Your bag", body, tab="/cart")


@ft.component
def CartRow(product: Product, quantity: int):
    state = ft.use_context(AppStateContext)

    return ft.Row(
        spacing=theme.Space.M,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            ft.Container(
                width=theme.THUMBNAIL_WIDTH,
                height=theme.THUMBNAIL_HEIGHT,
                bgcolor=theme.SOFT,
                clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                content=ft.Image(src=state.product_image(product.id, product.image), fit=ft.BoxFit.COVER),
            ),
            ft.Column(
                expand=True,
                spacing=theme.Space.XS,
                controls=[
                    ft.Text(product.name, theme_style=theme.Text.TITLE, color=theme.INK),
                    ft.Text(format_price(product.price_cents), theme_style=theme.Text.BODY, color=theme.MUTED),
                    ft.Row(
                        spacing=theme.Space.S,
                        controls=[
                            ft.IconButton(icon=ft.Icons.REMOVE, icon_size=theme.Space.M, on_click=lambda: state.change_quantity(product.id, -1)),
                            ft.Text(str(quantity), theme_style=theme.Text.BODY, color=theme.INK),
                            ft.IconButton(icon=ft.Icons.ADD, icon_size=theme.Space.M, on_click=lambda: state.change_quantity(product.id, 1)),
                        ],
                    ),
                ],
            ),
            ft.Text(format_price(product.price_cents * quantity), theme_style=theme.Text.BODY, color=theme.INK),
        ],
    )
