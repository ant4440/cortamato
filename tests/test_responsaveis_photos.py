import tempfile
import unittest
from pathlib import Path
from typing import cast
from unittest.mock import patch

import flet as ft

from Controllers.responsaveis_controller import ResponsaveisController
from Model.responsaveis import Responsavel, listar_responsaveis
from View.responsaveis_view import build_responsaveis_view


class ResponsaveisPhotoTests(unittest.TestCase):
    def test_listar_responsaveis_includes_profile_photo_path(self) -> None:
        with patch(
            "Model.responsaveis._fetch",
            return_value=[
                (7, "Ana Silva", "ana@example.com", 1, "professor", "ana.png")
            ],
        ):
            users = listar_responsaveis()

        self.assertEqual(users[0].foto_perfil, "ana.png")

    def test_responsaveis_avatar_uses_existing_local_profile_photo(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            photo_path = Path(directory) / "ana.png"
            photo_path.write_bytes(b"photo")
            user = Responsavel(
                7,
                "Ana Silva",
                "ana@example.com",
                True,
                "professor",
                "ana.png",
            )

            class ControllerStub:
                def listar_responsaveis(self) -> list[Responsavel]:
                    return [user]

            with patch(
                "View.profile_photos.PROFILE_PHOTOS_DIRECTORY",
                Path(directory),
            ):
                content = build_responsaveis_view(
                    cast(ft.Page, object()),
                    cast(ResponsaveisController, ControllerStub()),
                    {
                        "error": "#ff0000",
                        "muted": "#777777",
                        "primary": "#536B7B",
                        "background": "#ffffff",
                        "surface": "#ffffff",
                        "border": "#dddddd",
                        "text": "#000000",
                    },
                    lambda control, padding: ft.Container(content=control),
                )

            avatar = (
                content.controls[2]
                .content.controls[0]
                .controls[0]
                .content.controls[0]
            )
            self.assertEqual(avatar.foreground_image_src, str(photo_path))


if __name__ == "__main__":
    unittest.main()
