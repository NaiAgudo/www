import csv
import io
from typing import Any

import mysql.connector
from mysql.connector import Error
from mysql.connector.abstracts import MySQLConnectionAbstract
from mysql.connector.pooling import PooledMySQLConnection

from model.DB_error import DBConnectionError, DBQueryError
from model.User import FIELDS, User

Connection = PooledMySQLConnection | MySQLConnectionAbstract

SELECT_USERS: str = "SELECT id, nombre, ape1, ape2, fechanac FROM usuarios"
Params = tuple[str | int, ...]


def connect(config: dict[str, str]) -> Connection:
    try:
        return mysql.connector.connect(
            host=config["host"],
            user=config["user"],
            password=config["pw"],
            database=config["db"],
            charset="utf8mb4",
        )
    except Error as error:
        raise DBConnectionError(
            "No se pudo conectar con la base de datos: " + str(error)
        ) from error


def close(cnx: Connection) -> None:
    try:
        cnx.close()
    except Error:
        return None


def fetch_rows(
    cnx: Connection, query: str, params: Params = ()
) -> list[tuple[Any, ...]]:
    rows: list[tuple[Any, ...]] = []
    cursor: Any = cnx.cursor()

    try:
        cursor.execute(query, params)
        rows = cursor.fetchall()
    except Error as error:
        raise DBQueryError("Error en la consulta: " + str(error)) from error
    finally:
        cursor.close()
    return rows


def execute_write(cnx: Connection, query: str, params: Params) -> int:
    last_id: int = 0
    cursor: Any = cnx.cursor()

    try:
        cursor.execute(query, params)
        cnx.commit()
        last_id = cursor.lastrowid or 0
    except Error as error:
        raise DBQueryError("Error al guardar datos: " + str(error)) from error
    finally:
        cursor.close()
    return last_id


def row_to_user(row: tuple[Any, ...]) -> User:
    return User(row[0], row[1], row[2], row[3], row[4])


def add_user(cnx: Connection, user: User) -> int:
    query: str = (
        "INSERT INTO usuarios (nombre, ape1, ape2, fechanac) "
        "VALUES (%s, %s, %s, %s)"
    )

    return execute_write(
        cnx, query, (user.nombre, user.ape1, user.ape2, user.fechanac)
    )


def get_users(cnx: Connection, text: str = "") -> list[User]:
    query: str = (
        SELECT_USERS + " WHERE nombre LIKE %s OR ape1 LIKE %s "
        "OR ape2 LIKE %s OR fechanac LIKE %s ORDER BY id"
    )
    pattern: str = "%" + text + "%"
    rows: list[tuple[Any, ...]] = fetch_rows(
        cnx, query, (pattern, pattern, pattern, pattern)
    )

    return [row_to_user(row) for row in rows]


def get_user_by_id(cnx: Connection, user_id: int) -> User | None:
    query: str = SELECT_USERS + " WHERE id = %s"
    rows: list[tuple[Any, ...]] = fetch_rows(cnx, query, (user_id,))

    if not rows:
        return None
    return row_to_user(rows[0])


def update_user(cnx: Connection, user: User) -> None:
    query: str = (
        "UPDATE usuarios SET nombre = %s, ape1 = %s, ape2 = %s, "
        "fechanac = %s WHERE id = %s"
    )

    execute_write(
        cnx,
        query,
        (user.nombre, user.ape1, user.ape2, user.fechanac, int(user.id)),
    )


def delete_user(cnx: Connection, user_id: int) -> None:
    query: str = "DELETE FROM usuarios WHERE id = %s"

    execute_write(cnx, query, (user_id,))


def users_to_csv(users: list[User]) -> str:
    buffer: io.StringIO = io.StringIO()
    writer: Any = csv.writer(buffer, lineterminator="")
    lines: list[str] = []

    writer.writerow(FIELDS)
    lines.append(buffer.getvalue())
    lines.extend(user.to_csv() for user in users)
    return "\n".join(lines)


def users_to_json(users: list[User]) -> str:
    if not users:
        return "[]"
    return "[\n" + ",\n".join("  " + user.to_json() for user in users) + "\n]"


def yaml_item(user: User) -> str:
    lines: list[str] = user.to_yaml().split("\n")

    return "- " + lines[0] + "".join("\n  " + line for line in lines[1:])


def users_to_yaml(users: list[User]) -> str:
    if not users:
        return "[]"
    return "\n".join(yaml_item(user) for user in users)


def users_to_toml(users: list[User]) -> str:
    return "\n\n".join("[[usuarios]]\n" + user.to_toml() for user in users)


def download_users(cnx: Connection, formato: str = "csv") -> str:
    users: list[User] = get_users(cnx)

    if formato == "csv":
        return users_to_csv(users)
    if formato == "json":
        return users_to_json(users)
    if formato == "yaml":
        return users_to_yaml(users)
    if formato == "toml":
        return users_to_toml(users)
    raise ValueError("Formato no soportado: " + formato)