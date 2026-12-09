import logging
import traceback

import flet as ft

LOG_LEVEL = logging.INFO
logging.basicConfig(format="%(levelname)s %(name)s: %(message)s")
logging.getLogger("app").setLevel(LOG_LEVEL)


async def main(page: ft.Page):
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
        page.bgcolor = "#FFFFFF"
        page.controls.clear()
        page.add(
            ft.SafeArea(
                ft.Column(
                    [
                        ft.Text("Startup Error:", size=18, weight=ft.FontWeight.BOLD, color="red"),
                        ft.Text(traceback.format_exc(), selectable=True, size=12, color="black"),
                    ],
                    scroll=ft.ScrollMode.AUTO,
                )
            )
        )
        page.update()


ft.run(main)
