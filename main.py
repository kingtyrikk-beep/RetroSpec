import logging

import theme
from app import App

import flet as ft

LOG_LEVEL = logging.INFO  # switch to logging.DEBUG while diagnosing
logging.basicConfig(format="%(levelname)s %(name)s: %(message)s")
logging.getLogger("app").setLevel(LOG_LEVEL)


def main(page: ft.Page):
    page.title = "Shopify Storefront"
    page.fonts = theme.GOOGLE_FONTS
    page.theme = theme.build_theme()
    page.dark_theme = theme.build_dark_theme()
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = theme.PAPER
    page.render_views(App)


ft.run(main)
