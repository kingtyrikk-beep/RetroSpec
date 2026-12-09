"""Small, consistent in-app confirmation messages."""

import flet as ft

import theme


def show_message(text: str) -> None:
    ft.context.page.show_dialog(
        ft.SnackBar(content=ft.Text(text), bgcolor=theme.INK)
    )
