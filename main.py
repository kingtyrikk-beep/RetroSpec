import logging
import traceback

import flet as ft

LOG_LEVEL = logging.INFO
logging.basicConfig(format="%(levelname)s %(name)s: %(message)s")
logging.getLogger("app").setLevel(LOG_LEVEL)


def show_error(page: ft.Page, details: str):
    page.bgcolor = "#FFFFFF"
    page.views.clear()
    page.controls.clear()
    page.add(
        ft.SafeArea(
            ft.Column(
                [
                    ft.Text("App Error:", size=18, weight=ft.FontWeight.BOLD, color="red"),
                    ft.Text(details, selectable=True, size=12, color="black"),
                ],
                scroll=ft.ScrollMode.AUTO,
            )
        )
    )
    page.update()


def main(page: ft.Page):
    page.on_error = lambda e: show_error(page, str(e.data))
    try:
        import theme
        from app import App

        page.title = "RetroSpec"
        page.fonts = theme.GOOGLE_FONTS
        page.theme = theme.build_theme()
        page.dark_theme = theme.build_dark_theme()
        page.theme_mode = ft.ThemeMode.LIGHT
        page.bgcolor = theme.PAPER
        page.render_views(App)
    except Exception:
        show_error(page, traceback.format_exc())


ft.run(main)
