"""Management of the people who can sign in to the app (Responsáveis).

Works with the existing ``utilizador`` table. If the optional ``perfil`` /
``utilizador_perfil`` tables exist, the profile is read and stored too;
if they don't, everything still works without profiles.
"""

from dataclasses import dataclass

from mysql.connector import Error

from Model.auth import MAX_PASSWORD_LENGTH, hash_password, is_valid_email
from SQL.connection import close_connection, get_connection


_TABELA_EM_FALTA = 1146


@dataclass(frozen=True)
class Responsavel:
    id: int
    nome: str
    email: str
    ativo: bool
    perfil: str
    foto_perfil: str | None = None


@dataclass(frozen=True)
class Perfil:
    id: int
    nome: str


def listar_perfis() -> list[Perfil]:
    """Return the available profiles (empty if the schema has none)."""
    try:
        return [Perfil(*row) for row in _fetch("SELECT id, nome FROM perfil ORDER BY id")]
    except Error as exc:
        if exc.errno == _TABELA_EM_FALTA:
            return []
        raise ConnectionError(f"Unable to load profiles from MySQL: {exc}") from exc


def listar_responsaveis() -> list[Responsavel]:
    try:
        rows = _fetch(
            """
            SELECT
                u.id,
                u.nome,
                u.email,
                u.ativo,
                COALESCE(p.nome, ''),
                u.foto_perfil
            FROM utilizador AS u
            LEFT JOIN utilizador_perfil AS up ON up.utilizador_id = u.id
            LEFT JOIN perfil AS p ON p.id = up.perfil_id
            ORDER BY u.nome, u.id
            """
        )
    except Error as exc:
        if exc.errno != _TABELA_EM_FALTA:
            raise ConnectionError(f"Unable to load users from MySQL: {exc}") from exc
        try:
            rows = [
                (*row[:4], "", row[4])
                for row in _fetch(
                    """
                    SELECT id, nome, email, ativo, foto_perfil
                    FROM utilizador
                    ORDER BY nome, id
                    """
                )
            ]
        except Error as inner:
            raise ConnectionError(f"Unable to load users from MySQL: {inner}") from inner
    return [
        Responsavel(r[0], r[1], r[2], bool(r[3]), r[4], r[5])
        for r in rows
    ]


def criar_responsavel(
    nome: str,
    email: str,
    password: str,
    idperfil: int | None,
) -> None:
    nome = nome.strip()
    email = email.strip()
    if not nome or len(nome) > 150:
        raise ValueError("O nome é obrigatório e deve ter até 150 caracteres.")
    if not is_valid_email(email):
        raise ValueError("Introduza um email válido.")
    if len(password) > MAX_PASSWORD_LENGTH:
        raise ValueError("A palavra-passe excede o limite permitido.")
    encoded = hash_password(password)  # raises ValueError if too short

    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO utilizador (nome, email, password_hash) VALUES (%s, %s, %s)",
            (nome, email, encoded),
        )
        if idperfil is not None:
            cursor.execute(
                "INSERT INTO utilizador_perfil (utilizador_id, perfil_id) VALUES (%s, %s)",
                (cursor.lastrowid, idperfil),
            )
        connection.commit()
    except Error as exc:
        try:
            connection.rollback()
        except Error:
            pass
        if exc.errno == 1062:
            raise ValueError("Já existe um responsável com esse email.") from exc
        raise ConnectionError(f"Unable to create user in MySQL: {exc}") from exc
    finally:
        _close(cursor, connection)


def definir_ativo(idutilizador: int, ativo: bool) -> None:
    if idutilizador <= 0:
        raise ValueError("O identificador do utilizador é inválido.")
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        if not ativo:
            try:
                cursor.execute(
                    """
                    SELECT EXISTS(
                        SELECT 1
                        FROM utilizador_perfil AS up
                        JOIN perfil AS p ON p.id = up.perfil_id
                        WHERE up.utilizador_id = %s AND p.nome = 'admin'
                    )
                    """,
                    (idutilizador,),
                )
                if cursor.fetchone()[0]:
                    raise ValueError(
                        "A conta de administrador não pode ser desativada."
                    )
            except Error as exc:
                if exc.errno != _TABELA_EM_FALTA:
                    raise

        cursor.execute(
            "UPDATE utilizador SET ativo = %s WHERE id = %s",
            (bool(ativo), idutilizador),
        )
        connection.commit()
    except Error as exc:
        raise ConnectionError(f"Unable to update user in MySQL: {exc}") from exc
    finally:
        _close(cursor, connection)


def redefinir_password(idutilizador: int, password: str) -> None:
    if idutilizador <= 0:
        raise ValueError("O identificador do utilizador é inválido.")
    if len(password) > MAX_PASSWORD_LENGTH:
        raise ValueError("A palavra-passe excede o limite permitido.")
    _write(
        "UPDATE utilizador SET password_hash = %s WHERE id = %s",
        (hash_password(password), idutilizador),
        "Unable to reset password",
    )


def _fetch(query: str, parameters: tuple = ()) -> list[tuple]:
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute(query, parameters)
        return cursor.fetchall()
    finally:
        _close(cursor, connection)


def _write(query: str, parameters: tuple, operation: str) -> None:
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute(query, parameters)
        connection.commit()
    except Error as exc:
        raise ConnectionError(f"{operation} in MySQL: {exc}") from exc
    finally:
        _close(cursor, connection)


def _close(cursor, connection) -> None:
    try:
        if cursor is not None:
            cursor.close()
    finally:
        close_connection(connection)
