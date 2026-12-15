"""Responsáveis (user accounts) management interface."""

import logging
from collections.abc import Callable

import flet as ft

from Controllers.responsaveis_controller import ResponsaveisController
from Model.auth import MIN_PASSWORD_LENGTH
from Model.responsaveis import Responsavel
from View.profile_photos import profile_photo_source


logger = logging.getLogger(__name__)

PERFIL_NOMES = {
    "admin": "Administrador",
    "professor": "Professor",
    "diretor_turma": "Diretor de Turma",
    "secretariado": "Secretariado",
    "secretariado_inscricoes": "Secretariado de Inscrições",
    "secretariado_partida": "Secretariado de Partida",
    "secretariado_meta": "Secretariado de Meta",
}


def build_responsaveis_view(
    page: ft.Page,
    controller: ResponsaveisController,
    palette: dict[str, str],
    panel_builder: Callable[..., ft.Container],
    current_user_id: int | None = None,
    read_only: bool = False,
) -> ft.Control:
    rows_list = ft.Column(spacing=8, tight=True)
    status_text = ft.Text("", size=13, color=palette["error"], visible=False)
    empty_text = ft.Text(
        "Ainda não existem responsáveis registados.",
        size=13,
        color=palette["muted"],
        visible=False,
    )

    def show_error(message: str) -> None:
        status_text.value = message
        status_text.visible = True

    def clear_error() -> None:
        status_text.value = ""
        status_text.visible = False

    def perfil_label(name: str) -> str:
        return PERFIL_NOMES.get(name, name) if name else "Sem perfil"

    def initials(name: str) -> str:
        parts = [part for part in name.split() if part]
        if not parts:
            return "?"
        if len(parts) == 1:
            return parts[0][:2].upper()
        return (parts[0][0] + parts[-1][0]).upper()

    def responsavel_row(item: Responsavel) -> ft.Container:
        is_self = current_user_id is not None and item.id == current_user_id
        actions: list[ft.Control] = []
        if not read_only:
            actions.append(
                ft.IconButton(
                    icon=ft.Icons.KEY_ROUNDED,
                    icon_color=palette["primary"],
                    tooltip="Redefinir palavra-passe",
                    style=ft.ButtonStyle(
                        bgcolor=palette["background"],
                        shape=ft.CircleBorder(),
                    ),
                    on_click=lambda _event, r=item: open_password_form(r),
                )
            )
            actions.append(
                ft.IconButton(
                    icon=(
                        ft.Icons.BLOCK_ROUNDED
                        if item.ativo
                        else ft.Icons.CHECK_CIRCLE_ROUNDED
                    ),
                    icon_color=(
                        palette["error"] if item.ativo else "#16A34A"
                    ),
                    tooltip=(
                        "Não é possível desativar a sua própria conta"
                        if is_self
                        else "Desativar conta" if item.ativo else "Ativar conta"
                    ),
                    disabled=is_self,
                    style=ft.ButtonStyle(
                        bgcolor=palette["background"],
                        shape=ft.CircleBorder(),
                    ),
                    on_click=lambda _event, r=item: toggle_active(r),
                )
            )
        return ft.Container(
            content=ft.Row(
                [
                    ft.CircleAvatar(
                        content=ft.Text(
                            initials(item.nome),
                            size=13,
                            weight=ft.FontWeight.W_600,
                            color="#FFFFFF",
                        ),
                        bgcolor=palette["primary"],
                        radius=20,
                        foreground_image_src=profile_photo_source(
                            item.foto_perfil
                        ),
                    ),
                    ft.Column(
                        [
                            ft.Text(
                                item.nome + (" (você)" if is_self else ""),
                                size=15,
                                weight=ft.FontWeight.W_600,
                                color=palette["text"],
                            ),
                            ft.Text(item.email, size=12, color=palette["muted"]),
                        ],
                        spacing=2,
                        expand=True,
                    ),
                    ft.Container(
                        content=ft.Text(
                            perfil_label(item.perfil),
                            size=12,
                            color=palette["muted"],
                        ),
                        padding=ft.Padding.symmetric(horizontal=10, vertical=4),
                        bgcolor=palette["background"],
                        border_radius=20,
                    ),
                    ft.Container(
                        content=ft.Icon(
                            ft.Icons.CIRCLE,
                            size=10,
                            color="#16A34A" if item.ativo else palette["error"],
                            tooltip="Ativo" if item.ativo else "Desativado",
                        ),
                        padding=ft.Padding.all(8),
                    ),
                    *actions,
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=14,
            ),
            padding=ft.Padding.symmetric(horizontal=16, vertical=12),
            bgcolor=palette["surface"],
            border=ft.Border.all(1, palette["border"]),
            border_radius=10,
        )

    def refresh(update_page: bool = True) -> None:
        clear_error()
        try:
            items = [
                item
                for item in controller.listar_responsaveis()
                if item.perfil != "admin"
            ]
            rows_list.controls = [responsavel_row(i) for i in items]
            empty_text.visible = not items
        except ConnectionError:
            logger.exception("Could not load users")
            rows_list.controls = []
            empty_text.visible = False
            show_error("Não foi possível carregar os responsáveis.")
        if update_page:
            page.update()

    def toggle_active(item: Responsavel) -> None:
        clear_error()
        try:
            controller.definir_ativo(item.id, not item.ativo)
        except (ValueError, ConnectionError) as exc:
            logger.exception("Could not update user")
            show_error(
                str(exc) if isinstance(exc, ValueError)
                else "Não foi possível atualizar a conta."
            )
            page.update()
            return
        refresh()

    def open_form() -> None:
        try:
            perfis = controller.listar_perfis()
        except ConnectionError:
            logger.exception("Could not load profiles")
            perfis = []

        name = ft.TextField(label="Nome", width=420, autofocus=True)
        email = ft.TextField(
            label="Email",
            keyboard_type=ft.KeyboardType.EMAIL,
            width=420,
        )
        password = ft.TextField(
            label=f"Palavra-passe (mínimo {MIN_PASSWORD_LENGTH} caracteres)",
            password=True,
            can_reveal_password=True,
            width=420,
        )
        profile = ft.Dropdown(
            label="Perfil",
            width=420,
            options=[
                ft.DropdownOption(key=str(p.id), text=perfil_label(p.nome))
                for p in perfis
            ],
            visible=bool(perfis),
        )
        feedback = ft.Text("", size=12, color=palette["error"], visible=False)

        def save(_event: object) -> None:
            feedback.value = ""
            feedback.visible = False
            try:
                controller.criar_responsavel(
                    name.value or "",
                    email.value or "",
                    password.value or "",
                    int(profile.value) if profile.value else None,
                )
            except ValueError as exc:
                feedback.value = str(exc)
                feedback.visible = True
                page.update()
                return
            except ConnectionError:
                logger.exception("Could not create user")
                feedback.value = "Não foi possível guardar. Tente novamente."
                feedback.visible = True
                page.update()
                return
            page.pop_dialog()
            refresh()

        page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title="Adicionar responsável",
                content=ft.Column(
                    [name, email, password, profile, feedback],
                    tight=True,
                    spacing=10,
                    width=420,
                ),
                content_padding=ft.Padding.symmetric(horizontal=20, vertical=12),
                actions=[
                    ft.TextButton(
                        content="Cancelar",
                        on_click=lambda _event: page.pop_dialog(),
                    ),
                    ft.FilledButton(content="Guardar", on_click=save),
                ],
                actions_alignment=ft.MainAxisAlignment.END,
            )
        )

    def open_password_form(item: Responsavel) -> None:
        password = ft.TextField(
            label=f"Nova palavra-passe (mínimo {MIN_PASSWORD_LENGTH} caracteres)",
            password=True,
            can_reveal_password=True,
            width=380,
            autofocus=True,
        )
        feedback = ft.Text("", size=12, color=palette["error"], visible=False)

        def save(_event: object) -> None:
            try:
                controller.redefinir_password(item.id, password.value or "")
            except ValueError as exc:
                feedback.value = str(exc)
                feedback.visible = True
                page.update()
                return
            except ConnectionError:
                logger.exception("Could not reset password")
                feedback.value = "Não foi possível guardar a palavra-passe."
                feedback.visible = True
                page.update()
                return
            page.pop_dialog()

        page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=f"Redefinir palavra-passe · {item.nome}",
                content=ft.Column(
                    [password, feedback],
                    tight=True,
                    spacing=10,
                    width=380,
                ),
                actions=[
                    ft.TextButton(
                        content="Cancelar",
                        on_click=lambda _event: page.pop_dialog(),
                    ),
                    ft.FilledButton(content="Guardar", on_click=save),
                ],
                actions_alignment=ft.MainAxisAlignment.END,
            )
        )

    add_button = ft.IconButton(
        icon=ft.Icons.ADD,
        tooltip="Adicionar responsável",
        visible=not read_only,
        on_click=lambda _event: open_form(),
        style=ft.ButtonStyle(overlay_color=ft.Colors.TRANSPARENT),
        splash_color=ft.Colors.TRANSPARENT,
    )
    refresh_button = ft.IconButton(
        icon=ft.Icons.REFRESH,
        tooltip="Atualizar",
        on_click=lambda _event: refresh(),
    )

    content = ft.Column(
        [
            status_text,
            ft.Row(
                [
                    ft.Text(
                        "Contas com acesso à aplicação.",
                        size=13,
                        color=palette["muted"],
                        expand=True,
                    ),
                    ft.Row([add_button, refresh_button], spacing=0),
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            panel_builder(
                ft.Column([rows_list, empty_text], spacing=14, tight=True),
                padding=18,
            ),
        ],
        spacing=12,
        tight=True,
    )
    refresh(update_page=False)
    return content
