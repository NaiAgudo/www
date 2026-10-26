from collections.abc import Callable
from pathlib import Path

from controller.menu_mgmt import delete, download_db, edit, register, view
from view.menu import (
    ask_option,
    ask_password,
    print_menu,
    show_error,
    show_message,
)

FILE_PATH: Path = Path(__file__).resolve().parent.parent / "conf.txt"
DEBUG: bool = False
ERROR_KEY: str = "error"
REQUIRED_KEYS: tuple[str, ...] = ("user", "pw", "host", "db", "admin_pw")
MAX_ATTEMPTS: int = 3
EXIT_OPTION: int = 6


def parse_line(line: str) -> tuple[str, str]:
    key: str
    value: str

    key, _, value = line.partition("=")
    return key.strip(), value.strip()


def read_pairs(path: Path) -> dict[str, str]:
    pairs: dict[str, str] = {}
    key: str
    value: str

    with open(path, "r", encoding="utf-8") as file:
        for line in file:
            if "=" in line:
                key, value = parse_line(line)
                pairs[key] = value
    return pairs


def missing_keys(config: dict[str, str]) -> list[str]:
    return [key for key in REQUIRED_KEYS if key not in config]


def load_config() -> dict[str, str]:
    config: dict[str, str]
    absent: list[str]

    try:
        config = read_pairs(FILE_PATH)
    except FileNotFoundError:
        return {ERROR_KEY: "No se encuentra el fichero conf.txt"}
    except (OSError, UnicodeDecodeError) as e:
        return {ERROR_KEY: "Error al leer conf.txt: " + str(e)}

    absent = missing_keys(config)
    if absent:
        return {ERROR_KEY: "Faltan datos en conf.txt: " + ", ".join(absent)}
    return config


def mask_config(config: dict[str, str]) -> dict[str, str]:
    return {**config, "pw": "***", "admin_pw": "***"}


def check_admin(config: dict[str, str]) -> bool:
    attempt: int

    for attempt in range(MAX_ATTEMPTS):
        if ask_password() == config["admin_pw"]:
            return True
        show_error(f"Clave incorrecta ({attempt + 1}/{MAX_ATTEMPTS})")
    return False


def get_actions() -> dict[int, Callable[[dict[str, str]], None]]:
    return {
        1: register,
        2: edit,
        3: delete,
        4: view,
        5: download_db,
    }


def dispatch(option: int, config: dict[str, str]) -> None:
    actions: dict[int, Callable[[dict[str, str]], None]] = get_actions()

    if option in actions:
        actions[option](config)
    else:
        show_error("Opción no válida")


def run_app(config: dict[str, str]) -> None:
    end: bool = False
    option: int

    if DEBUG:
        print(mask_config(config))
    if ERROR_KEY in config:
        show_error(config[ERROR_KEY])
        return None
    if not check_admin(config):
        show_error("Demasiados intentos fallidos. Saliendo.")
        return None
    while not end:
        print_menu()
        option = ask_option()
        end = option == EXIT_OPTION
        if end:
            show_message("Hasta pronto.")
        else:
            dispatch(option, config)
    return None