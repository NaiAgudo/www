import csv
import io
import json
from typing import Any

FIELDS: tuple[str, ...] = ("id", "nombre", "ape1", "ape2", "fechanac")


class User:
    """Clase de datos para la gestión de un usuario."""

    def __init__(
        self, id: str, nombre: str, ape1: str, ape2: str, fechanac: str
    ) -> None:
        self._id: str = User._sanitize(id)
        self._nombre: str = User._sanitize(nombre)
        self._ape1: str = User._sanitize(ape1)
        self._ape2: str = User._sanitize(ape2)
        self._fechanac: str = User._sanitize(fechanac)

    @staticmethod
    def _sanitize(value: str) -> str:
        return " ".join(str(value).split())

    @property
    def id(self) -> str:
        return self._id

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def ape1(self) -> str:
        return self._ape1

    @property
    def ape2(self) -> str:
        return self._ape2

    @property
    def fechanac(self) -> str:
        return self._fechanac

    def __serialize__(self) -> dict[str, str]:
        return {
            "id": self._id,
            "nombre": self._nombre,
            "ape1": self._ape1,
            "ape2": self._ape2,
            "fechanac": self._fechanac,
        }

    def to_csv(self) -> str:
        buffer: io.StringIO = io.StringIO()
        writer: Any = csv.writer(buffer, lineterminator="")

        writer.writerow(self.__serialize__().values())
        return buffer.getvalue()

    def to_json(self) -> str:
        return json.dumps(self.__serialize__(), ensure_ascii=False)

    def to_yaml(self) -> str:
        data: dict[str, str] = self.__serialize__()

        return "\n".join(
            f"{key}: {json.dumps(value, ensure_ascii=False)}"
            for key, value in data.items()
        )

    def to_toml(self) -> str:
        data: dict[str, str] = self.__serialize__()

        return "\n".join(
            f"{key} = {json.dumps(value, ensure_ascii=False)}"
            for key, value in data.items()
        )