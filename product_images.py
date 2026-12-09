"""Device photo picking for product image overrides."""

import flet as ft


class ProductImagePicker:
    def __init__(self):
        self._picker = ft.FilePicker()

    async def pick(self) -> bytes | None:
        files = await self._picker.pick_files(
            dialog_title="Choose a product photo",
            file_type=ft.FilePickerFileType.IMAGE,
            allow_multiple=False,
            with_data=True,
            compression_quality=75,
        )
        if not files:
            return None

        selected = files[0]
        if selected.bytes is not None:
            return selected.bytes
        if selected.path:
            with open(selected.path, "rb") as photo_file:
                return photo_file.read()
        raise ValueError("The selected photo could not be read. Try another image.")
