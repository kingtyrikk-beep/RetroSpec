"""Storefront landing screen and reusable product tiles."""

import flet as ft

import theme
from components.screen import Screen
from data import Product, format_price
from state import AppStateContext


@ft.component
def HomeScreen():
    state = ft.use_context(AppStateContext)
    query, set_query = ft.use_state("")
    normalized = query.strip().lower()

    def open_customizer():
        state.request_owner_access()

    products = [
        product
        for product in state.products
        if normalized in product.name.lower() or normalized in product.category.lower()
    ]

    body = ft.Column(
        expand=True,
        spacing=theme.Space.M,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        controls=[
            ft.Container(
                padding=ft.Padding.symmetric(horizontal=theme.Space.L, vertical=theme.Space.XS),
                border_radius=theme.Radius.S,
                bgcolor=ft.Colors.PRIMARY,
                content=ft.Text(state.settings.banner_text, theme_style=theme.Text.LABEL, color=ft.Colors.ON_PRIMARY, text_align=ft.TextAlign.CENTER),
            ),
            ft.Column(
                spacing=theme.Space.XS,
                controls=[
                    ft.Text(state.settings.hero_heading, size=theme.Text.HERO_SIZE, color=theme.INK, weight=ft.FontWeight.W_600),
                    ft.Text(state.settings.hero_subheading, theme_style=theme.Text.BODY, color=theme.MUTED),
                ],
            ),
            ft.TextField(
                value=query,
                hint_text="Search the edit",
                prefix_icon=ft.Icons.SEARCH,
                filled=True,
                fill_color=theme.WHITE,
                border={
                    ft.ControlState.DEFAULT: ft.OutlineInputBorder(
                        border_radius=theme.Radius.PILL,
                        side=ft.BorderSide(width=theme.BORDER_WIDTH, color=theme.LINE),
                    ),
                    ft.ControlState.FOCUSED: ft.OutlineInputBorder(
                        border_radius=theme.Radius.PILL,
                        side=ft.BorderSide(width=theme.BORDER_WIDTH, color=ft.Colors.PRIMARY),
                    ),
                },
                on_change=lambda e: set_query(e.control.value),
                on_focus=lambda e: state.set_typing(True),
                on_blur=lambda e: state.set_typing(False),
                key="store-search",
            ),
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.END,
                controls=[
                    ft.Text("The collection", theme_style=theme.Text.TITLE, color=theme.INK),
                    ft.Text(f"{len(products)} pieces", theme_style=theme.Text.LABEL, color=theme.MUTED),
                ],
            ),
            ProductGrid(products, empty_message="No pieces match that search."),
            ft.Row(
                alignment=ft.MainAxisAlignment.END,
                controls=[
                    ft.IconButton(
                        icon=ft.Icons.TUNE,
                        icon_size=theme.Space.L,
                        opacity=0.25,
                        tooltip="Customize theme",
                        on_click=open_customizer,
                    )
                ],
            ),
        ],
    )
    return Screen(state.settings.store_title or "Shopify Storefront", body, tab="/")


@ft.component
def ProductGrid(products: list[Product], empty_message: str = "Nothing here yet."):
    if not products:
        return ft.Container(
            expand=True,
            alignment=ft.Alignment.CENTER,
            content=ft.Text(empty_message, color=theme.MUTED, text_align=ft.TextAlign.CENTER),
        )
    return ft.GridView(
        expand=True,
        max_extent=260,
        child_aspect_ratio=theme.PRODUCT_TILE_RATIO,
        spacing=theme.Space.L,
        run_spacing=theme.Space.XL,
        padding=ft.Padding.only(bottom=theme.Space.XL),
        controls=[ProductCard(product, key=product.id) for product in products],
    )


@ft.component
def ProductCard(product: Product):
    page = ft.context.page
    state = ft.use_context(AppStateContext)
    hovered, set_hovered = ft.use_state(False)

    def on_hover(event):
        set_hovered(event.data)

    def open_product():
        page.navigate(f"/products/{product.id}")

    return ft.Column(
        spacing=theme.Space.S,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        controls=[
            ft.Container(
                aspect_ratio=theme.PRODUCT_CARD_IMAGE_RATIO,
                bgcolor=theme.SOFT,
                clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                border_radius=ft.BorderRadius.all(state.settings.button_radius),
                border=ft.Border.all(theme.BORDER_WIDTH, theme.LINE) if state.settings.card_border else None,
                shadow=[
                    ft.BoxShadow(
                        blur_radius=10,
                        color=ft.Colors.with_opacity(0.15, ft.Colors.BLACK),
                    )
                ] if state.settings.card_shadow else None,
                content=ft.Container(
                    scale=theme.HOVER_SCALE if hovered else 1.0,
                    animate_scale=ft.Animation(duration=theme.HOVER_DURATION_MS, curve=ft.AnimationCurve.EASE_OUT),
                    content=ft.Image(src=state.product_image(product.id, product.image), fit=ft.BoxFit.COVER, gapless_playback=True, expand=True),
                ),
                on_click=open_product,
                on_hover=on_hover,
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
            ft.Column(
                spacing=theme.Space.XS,
                horizontal_alignment=ft.CrossAxisAlignment.START,
                controls=[
                    ft.Text(product.name, theme_style=theme.Text.TITLE, color=theme.INK, on_tap=open_product, max_lines=2, overflow=ft.TextOverflow.ELLIPSIS),
                    ft.Text(format_price(product.price_cents), theme_style=theme.Text.BODY, color=theme.INK),
                    *(
                        [ft.Text("Sold out", theme_style=theme.Text.LABEL, color=theme.MUTED)]
                        if not product.in_stock
                        else []
                    ),
                ],
            ),
        ],
    )
