"""Owner-only theme and catalog editor drawer."""

import logging

import flet as ft

import theme
from components.feedback import show_message
from components.theme_controls import ThemeDesignControls
from state import AppStateContext

log = logging.getLogger(f"app.{__name__}")


@ft.component
def ThemeCustomizerDrawer():
    state = ft.use_context(AppStateContext)
    page = ft.context.page

    async def done():
        state.set_typing(False)
        if page.views:
            await page.views[-1].close_end_drawer()

    return ft.NavigationDrawer(
        bgcolor=theme.PAPER,
        on_dismiss=state.revoke_owner_access,
        controls=[
            ft.Container(
                expand=True,
                padding=theme.Space.XL,
                content=ft.Column(
                    expand=True,
                    scroll=ft.ScrollMode.AUTO,
                    spacing=theme.Space.L,
                    horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                    controls=[
                        ft.Text("Theme Customizer", theme_style=theme.Text.HEADLINE, color=theme.INK),
                        StoreAppearanceSettings(),
                        ft.Divider(color=theme.LINE),
                        ProductEditingSection(),
                        ft.FilledButton(content=ft.Text("Done"), icon=ft.Icons.CHECK, on_click=done),
                    ],
                ),
            )
        ],
    )


@ft.component
def StoreAppearanceSettings():
    state = ft.use_context(AppStateContext)
    settings = state.settings

    async def change_theme_mode(event):
        await state.update_settings(theme_mode="dark" if event.control.value else "light")

    async def change_seed(event):
        await state.update_settings(seed_color=event.control.value)

    async def change_title(event):
        await state.update_settings(store_title=event.control.value)

    async def change_banner(event):
        await state.update_settings(banner_text=event.control.value)

    async def change_hero_heading(event):
        await state.update_settings(hero_heading=event.control.value)

    async def change_hero_subheading(event):
        await state.update_settings(hero_subheading=event.control.value)

    return ft.Column(
        spacing=theme.Space.L,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        controls=[
            ft.Switch(label="Dark Mode", value=settings.theme_mode == "dark", on_change=change_theme_mode),
            ft.Dropdown(
                label="Brand Accent Color",
                value=settings.seed_color,
                expand=True,
                options=[
                    ft.DropdownOption(key="blue", text="Ocean Blue"),
                    ft.DropdownOption(key="green", text="Forest Green"),
                    ft.DropdownOption(key="purple", text="Royal Purple"),
                    ft.DropdownOption(key="orange", text="Sunset Orange"),
                    ft.DropdownOption(key="pink", text="Rose Pink"),
                ],
                on_select=change_seed,
            ),
            ft.TextField(
                label="Store Name", value=settings.store_title, key="customizer-title",
                on_change=change_title, on_focus=lambda: state.set_typing(True),
                on_blur=lambda: state.set_typing(False),
            ),
            ft.TextField(
                label="Promo Banner Text", value=settings.banner_text, key="customizer-banner",
                on_change=change_banner, on_focus=lambda: state.set_typing(True),
                on_blur=lambda: state.set_typing(False),
            ),
            ft.TextField(
                label="Hero Heading", value=settings.hero_heading, key="customizer-hero-heading",
                on_change=change_hero_heading, on_focus=lambda: state.set_typing(True),
                on_blur=lambda: state.set_typing(False),
            ),
            ft.TextField(
                label="Hero Subheading", value=settings.hero_subheading,
                key="customizer-hero-subheading", multiline=True, min_lines=2, max_lines=3,
                on_change=change_hero_subheading, on_focus=lambda: state.set_typing(True),
                on_blur=lambda: state.set_typing(False),
            ),
            ThemeDesignControls(),
        ],
    )


@ft.component
def ProductEditingSection():
    state = ft.use_context(AppStateContext)
    saving, set_saving = ft.use_state(False)
    product_ids = [
        *[key for key in state.new_product_ids if key in state.product_drafts],
        *[
            key
            for key in state.product_drafts
            if key not in state.deleted_product_ids and key not in state.new_product_ids
        ],
    ]

    async def save_catalog():
        set_saving(True)
        try:
            await state.save_product_catalog()
            show_message("Product changes saved to your catalog")
        except Exception as error:
            log.exception("couldn't save product catalog changes")
            show_message(str(error) or "Couldn't save product changes.")
        finally:
            set_saving(False)

    return ft.Column(
        spacing=theme.Space.L,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        controls=[
            ft.Text("Edit Products", theme_style=theme.Text.TITLE, color=theme.INK),
            ft.Text(
                "Edit your catalog in one place. Prices are in dollars; a blank image URL keeps the current picture. New image URLs must use HTTPS.",
                theme_style=theme.Text.LABEL,
                color=theme.MUTED,
            ),
            ft.OutlinedButton(
                content=ft.Text("+ Add New Product"), icon=ft.Icons.ADD,
                on_click=state.add_new_product_draft,
            ),
            *[ProductEditor(product_id, key=f"product-editor-{product_id}") for product_id in product_ids],
            ft.FilledButton(
                content=ft.Text("Saving…" if saving else "Save Changes"),
                icon=ft.Icons.SAVE,
                on_click=save_catalog,
                disabled=saving,
            ),
        ],
    )


@ft.component
def ProductEditor(product_id: str):
    state = ft.use_context(AppStateContext)
    draft = state.product_drafts.get(product_id, {})
    current_product = next((item for item in state.products if item.id == product_id), None)
    is_new = product_id in state.new_product_ids

    def field(label: str, name: str, *, multiline: bool = False, hint: str | None = None):
        return ft.TextField(
            label=label,
            value=str(draft.get(name, "")),
            key=f"{product_id}-{name}",
            multiline=multiline,
            min_lines=3 if multiline else None,
            max_lines=5 if multiline else None,
            hint_text=hint,
            on_change=lambda event: state.update_product_draft(product_id, name, event.control.value),
            on_focus=lambda: state.set_typing(True),
            on_blur=lambda: state.set_typing(False),
        )

    async def upload_photo():
        try:
            if await state.upload_product_image(product_id):
                show_message("Product photo updated on this device")
        except Exception as error:
            log.exception("couldn't upload product photo")
            show_message(str(error) or "Couldn't use that photo.")

    return ft.Container(
        padding=theme.Space.M,
        bgcolor=theme.WHITE,
        border=ft.Border.all(theme.BORDER_WIDTH, theme.LINE),
        border_radius=theme.Radius.M,
        content=ft.Column(
            spacing=theme.Space.S,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text(str(draft.get("name", "")) or ("New product" if is_new else "Product"), color=theme.MUTED, expand=True),
                        ft.TextButton(
                            content=ft.Text("Delete"), icon=ft.Icons.DELETE_OUTLINE,
                            on_click=lambda: state.delete_product_draft(product_id),
                        ),
                    ],
                ),
                field("Name / Title", "name"),
                field("Price (dollars)", "price", hint="0.00"),
                field("Description", "description", multiline=True),
                field("Category / Collection", "category", hint="Apparel, Accessories…"),
                field("Badge / Tag", "badge", hint="New, Sale, Best Seller…"),
                field("Variants / Sizes (comma-separated)", "variants", hint="S, M, L, XL"),
                ft.Switch(
                    label="In Stock",
                    key=f"{product_id}-in-stock",
                    value=bool(draft.get("in_stock", True)),
                    on_change=lambda event: state.update_product_draft(product_id, "in_stock", event.control.value),
                ),
                field("Image URL", "image_url", hint="https://…"),
                *(
                    [ft.OutlinedButton(
                        content=ft.Text("Upload photo to this device"), icon=ft.Icons.UPLOAD_FILE,
                        on_click=upload_photo,
                    )]
                    if current_product is not None
                    else []
                ),
            ],
        ),
    )
