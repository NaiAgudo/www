from datetime import datetime
from getpass import getpass

from model.User import User

OPTIONS_MENU: dict[str, int] = {
    "Alta": 1,
    "Modificar": 2,
    "Baja": 3,
    "Ver": 4,
    "Descarga": 5,
    "Salir": 6,
}
FORMATS: tuple[str, ...] = ("json", "csv", "yaml", "toml")
DATE_FORMAT: str = "%d/%m/%Y"


def print_menu() -> None:
    name: str
    number: int

    print("\n* MENU *")
    print("----------")
    for name, number in OPTIONS_MENU.items():
        print(f"{number}: {name}")
    print("----------")


def get_option(option: str) -> int:
    text: str = option.strip()

    if text.isdecimal() and int(text) in OPTIONS_MENU.values():
        return int(text)
    return 0


def ask_option() -> int:
    return get_option(input("¿Opción? "))


def ask_password() -> str:
    return getpass("Clave de administrador: ")


def show_message(message: str) -> None:
    print(message)


def show_error(message: str) -> None:
    print("Error: " + message)


def ask_text(prompt: str) -> str:
    return input(prompt).strip()


def ask_field(prompt: str, current: str = "") -> str:
    suffix: str = f" [{current}]" if current else ""
    value: str = input(f"{prompt}{suffix}: ").strip()

    while not value and not current:
        show_error("El campo no puede estar vacío")
        value = input(f"{prompt}{suffix}: ").strip()
    return value or current


def is_valid_date(value: str) -> bool:
    try:
        datetime.strptime(value, DATE_FORMAT)
    except ValueError:
        return False
    return True


def ask_date(prompt: str, current: str = "") -> str:
    value: str = ask_field(prompt + " (dd/mm/aaaa)", current)

    while not is_valid_date(value):
        show_error("Fecha no válida")
        value = ask_field(prompt + " (dd/mm/aaaa)", current)
    return value


def get_user(current: User | None = None) -> User:
    base: User = current if current is not None else User("", "", "", "", "")

    return User(
        base.id,
        ask_field("Nombre", base.nombre),
        ask_field("Primer apellido", base.ape1),
        ask_field("Segundo apellido", base.ape2),
        ask_date("Fecha de nacimiento", base.fechanac),
    )


def get_format() -> str:
    value: str = input(f"Formato ({'/'.join(FORMATS)}): ").strip().lower()

    while value not in FORMATS:
        show_error("Formato no válido")
        value = input(f"Formato ({'/'.join(FORMATS)}): ").strip().lower()
    return value


def ask_id() -> int:
    value: str = input("Id del usuario: ").strip()

    while not value.isdecimal():
        show_error("El id debe ser un número")
        value = input("Id del usuario: ").strip()
    return int(value)


def ask_confirmation(question: str) -> bool:
    return input(question + " (s/n): ").strip().lower() == "s"


def format_user(user: User) -> str:
    return (
        f"{user.id:>4} | {user.nombre} {user.ape1} {user.ape2} "
        f"| {user.fechanac}"
    )


def show_user(user: User) -> None:
    print(format_user(user))


def show_users(users: list[User]) -> None:
    user: User

    if not users:
        show_message("No hay usuarios.")
        return None
    for user in users:
        show_user(user)
    return None