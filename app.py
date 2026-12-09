"""Application state, contexts, route table, and owner access gate."""

import logging

import flet as ft

import theme
from components.screen import CompactContext
from owner_access import verify_owner_password
from services.product_images import ProductImagePicker
from state import AppState, AppStateContext
from storage import Storage
from views.cart import CartScreen
from views.collection import CollectionScreen
from views.home import HomeScreen
from views.product import ProductScreen

log = logging.getLogger(f"app.{__name__}")

ROUTES = [
    ft.Route(
        component=HomeScreen,
        children=[
            ft.Route(path="collections/:slug", component=CollectionScreen),
            ft.Route(path="products/:id", component=ProductScreen),
        ],
    ),
    ft.Route(path="/cart", component=CartScreen),
]


def is_compact(width) -> bool:
    return not width or width < theme.COMPACT_BREAKPOINT


def build_owner_access_dialog(owner_password, access_error, verifying, submit_owner_password, close_access_dialog, set_owner_password):
    return ft.AlertDialog(
        modal=True,
        title=ft.Text("Owner Access Only", color=theme.INK),
        content=ft.Column(
            tight=True,
            spacing=theme.Space.S,
            controls=[
                ft.TextField(
                    label="Password",
                    value=owner_password,
                    password=True,
                    can_reveal_password=True,
                    autofocus=True,
                    read_only=verifying,
                    on_change=lambda event: set_owner_password(event.control.value),
                    on_submit=submit_owner_password,
                ),
                ft.Text(
                    access_error,
                    color=ft.Colors.ERROR,
                    visible=bool(access_error),
                ),
            ],
        ),
        actions=[
            ft.TextButton(
                content=ft.Text("Cancel"),
                on_click=close_access_dialog,
                disabled=verifying,
            ),
            ft.FilledButton(
                content=ft.Text("Checking…" if verifying else "Unlock"),
                on_click=submit_owner_password,
                disabled=verifying,
            ),
        ],
        on_dismiss=close_access_dialog,
    )


@ft.component
def App():
    page = ft.context.page
    compact, set_compact = ft.use_state(lambda: is_compact(page.width))
    state, _ = ft.use_state(lambda: AppState(Storage(), ProductImagePicker()))
    owner_password, set_owner_password = ft.use_state("")
    access_error, set_access_error = ft.use_state("")
    verifying, set_verifying = ft.use_state(False)

    async def submit_owner_password():
        if not owner_password:
            set_access_error("Enter the owner password to continue.")
            return

        set_verifying(True)
        set_access_error("")
        try:
            authorized = await verify_owner_password(owner_password)
        except Exception:
            log.exception("owner access verification request failed")
            set_access_error("Couldn't reach the access service. Try again.")
            set_verifying(False)
            return

        set_verifying(False)
        if not authorized:
            set_access_error("Access denied. Check the password and try again.")
            return

        state.authorize_owner_access(owner_password)
        set_owner_password("")
        set_access_error("")

    def close_access_dialog():
        state.close_owner_access_dialog()
        set_owner_password("")
        set_access_error("")

    ft.use_dialog(
        build_owner_access_dialog(
            owner_password,
            access_error,
            verifying,
            submit_owner_password,
            close_access_dialog,
            set_owner_password,
        )
        if state.owner_access_dialog_open
        else None
    )

    def watch_width():
        def on_resize(event):
            set_compact(is_compact(event.width))

        page.on_resize = on_resize
        return lambda: setattr(page, "on_resize", None)

    def sync_storefront_theme():
        settings = state.settings
        page.title = settings.store_title or "Shopify Storefront"
        options = {
            "font_family": settings.font_family,
            "background_name": settings.background_color,
            "surface_name": settings.surface_color,
            "surface_tint": settings.surface_tint,
            "button_radius": settings.button_radius,
            "card_shadow": settings.card_shadow,
        }
        page.theme = theme.build_theme(settings.seed_color, **options)
        page.dark_theme = theme.build_dark_theme(settings.seed_color, **options)
        page.theme_mode = ft.ThemeMode.DARK if settings.theme_mode == "dark" else ft.ThemeMode.LIGHT

    def watch_shortcut():
        async def on_keyboard(event):
            if state.typing or not (event.ctrl and event.shift and event.key.upper() == "E"):
                return
            state.request_owner_access()

        page.on_keyboard_event = on_keyboard
        return lambda: setattr(page, "on_keyboard_event", None)

    ft.use_effect(watch_width, [])
    ft.use_effect(state.load, [])
    ft.use_effect(
        sync_storefront_theme,
        [
            state.settings.theme_mode,
            state.settings.seed_color,
            state.settings.store_title,
            state.settings.font_family,
            state.settings.background_color,
            state.settings.surface_color,
            state.settings.surface_tint,
            state.settings.background_style,
            state.settings.background_image_url,
            state.settings.button_radius,
            state.settings.card_shadow,
        ],
    )
    ft.use_effect(watch_shortcut, [])

    return AppStateContext(
        state,
        lambda: CompactContext(compact, lambda: ft.Router(ROUTES, manage_views=True)),
    )
