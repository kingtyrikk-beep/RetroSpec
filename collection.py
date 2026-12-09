"""Collection browsing screen."""

import flet as ft

import theme
from components.screen import Screen
from data import CATEGORIES
from state import AppStateContext
from views.home import ProductGrid


@ft.component
def CollectionScreen():
    slug = ft.use_route_params()["slug"]
    state = ft.use_context(AppStateContext)
    category = next((item for item in CATEGORIES if item.lower() == slug.lower()), None)
    products = state.products if category in (None, "All") else tuple(item for item in state.products if item.category == category)
    title = "All pieces" if category in (None, "All") else category

    body = ft.Column(
        expand=True,
        spacing=theme.Space.L,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        controls=[
            ft.Text("A considered selection", theme_style=theme.Text.BODY, color=theme.MUTED),
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Text(title, size=theme.Text.HERO_SIZE, color=theme.INK, weight=ft.FontWeight.W_600),
                    ft.Text(f"{len(products)} pieces", theme_style=theme.Text.LABEL, color=theme.MUTED),
                ],
            ),
            ProductGrid(list(products), empty_message="This collection is on its way."),
        ],
    )
    return Screen(title, body)
