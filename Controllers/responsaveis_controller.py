"""Controller for managing responsáveis (user accounts)."""

from Model.responsaveis import (
    Perfil,
    Responsavel,
    criar_responsavel,
    definir_ativo,
    listar_perfis,
    listar_responsaveis,
    redefinir_password,
)


class ResponsaveisController:
    """Coordinates user-account requests from the view to the model."""

    def listar_responsaveis(self) -> list[Responsavel]:
        return listar_responsaveis()

    def listar_perfis(self) -> list[Perfil]:
        return listar_perfis()

    def criar_responsavel(
        self,
        nome: str,
        email: str,
        password: str,
        idperfil: int | None,
    ) -> None:
        criar_responsavel(nome, email, password, idperfil)

    def definir_ativo(self, idutilizador: int, ativo: bool) -> None:
        definir_ativo(idutilizador, ativo)

    def redefinir_password(self, idutilizador: int, password: str) -> None:
        redefinir_password(idutilizador, password)
