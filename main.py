import os
from configparser import ConfigParser
from typing import Any, Dict

from src.db_create import create_tables_db, db_create
from src.db_use import DBManager

FIRST_RUN_FLAG_NAME = ".first_run_done"


def get_flag_path(config_path: str) -> str:
    """
    Возвращает путь к флаговому файлу в той же папке, что и config.ini.
    """
    config_dir = os.path.dirname(config_path)
    return os.path.join(config_dir, FIRST_RUN_FLAG_NAME)


def load_countries_from_config(config_path: str) -> list:
    """
    Функция чтения данных из config/config.ini читает
    секцию [app] и возвращает словарь данных со странами.
    """
    config = ConfigParser()  # Пустой объект ConfigParser.
    config.read(config_path)  # Запись данных в объект.
    countries_str = config.get("app", "countries")  # Читает секцию [app].
    result = [
        c.strip() for c in countries_str.split(",") if c.strip()
    ]  # Разделяем строку для преобразования в лист.

    return result


def ask_country(default_countries: list) -> list:
    """Функция ввода локаций для поиска самолётов в них."""
    user_input = input(
        f"Введите страны через запятую (Enter — ввод стран(ы) из config.ini: {', '.join(default_countries)}): "
    ).strip()
    if not user_input:

        return default_countries
    new_countries: list = [
        c.strip() for c in user_input.split(",") if c.strip()
    ]  # Преобразуем str -> list.

    return new_countries


def save_countries_to_config(config_path: str, countries: list) -> None:
    """
    Сохраняет список стран в секцию [app] параметр countries в config.ini.
    """
    config = ConfigParser()
    config.read(config_path)
    config.set("app", "countries", ", ".join(countries))

    with open(config_path, "w", encoding="utf-8") as file:
        config.write(file)


def load_db_from_config(config_path: str) -> Dict[str, Any]:
    """
    Функция чтения настроек БД из config.ini читает секцию [db]
    и возвращает словарь параметров для подключения к PostgreSQL.
    """
    config = ConfigParser()  # Пустой объект ConfigParser.
    config.read(config_path)  # Запись данных в объект.
    # Заносим в словарь(input_data_db) данные из секции db.
    input_data_db = {
        "dbname": config.get("db", "dbname"),
        "user": config.get("db", "user"),
        "password": config.get("db", "password"),
        "host": config.get("db", "host"),
        "port": config.getint("db", "port"),
    }

    return input_data_db


# 2.2
def ask_update_mode(config_path: str) -> str:
    """
    При первом запуске всегда возвращает 'update'.
    На последующих запусках функция спрашивает у пользователя режим работы:
    1. update - перезапись,
    2. append - дополнение.
    Возвращает флаги 'update' или 'append'.
    """
    flag_path = get_flag_path(config_path)

    # Если флага нет — первый запуск.
    if not os.path.exists(flag_path):
        os.makedirs(os.path.dirname(flag_path), exist_ok=True)
        with open(flag_path, "w", encoding="utf-8") as f:
            f.write("ok\n")
        print("Первый запуск программы: выполняем полное обновление БД (режим update).")
        return "update"

    while True:
        answer = (
            input("Обновить данные БД (очистить и пересоздать таблицы)? y/n: ")
            .strip()
            .lower()
        )

        if answer == "y":

            return "update"
        if answer == "n":

            return "append"

        print("Некорректный ввод. Пожалуйста, введите 'y' или 'n'.")


if __name__ == "__main__":
    project_root = os.path.dirname(os.path.abspath(__file__))
    config_path = os.path.join(project_root, "config", "config.ini")

    default_countries = load_countries_from_config(config_path)  # 1.1
    user_countries = ask_country(default_countries)  # 1.2

    # Если пользователь ввёл что‑то своё — сохраняем это в config.ini.
    if user_countries != default_countries:
        save_countries_to_config(config_path, user_countries)  # 1.3
        countries = user_countries
    else:
        countries = default_countries

    # 2. Подключаемся к БД и решаем: чистить или дополнять
    db_cfg = load_db_from_config(config_path)  # 2.1

    # mode это результат ввода пользователем y/n.
    mode = ask_update_mode(config_path)  # 2.2

    if mode == "update":
        print("Пересоздаём БД и таблицы...")
        db_create(
            db_name=db_cfg["dbname"], user=db_cfg["user"], password=db_cfg["password"]
        )
        create_tables_db(
            db_name=db_cfg["dbname"], user=db_cfg["user"], password=db_cfg["password"]
        )
    else:
        print("Дополняем существующие данные...")
        # на всякий случай гарантируем, что таблицы есть
        create_tables_db(
            db_name=db_cfg["dbname"], user=db_cfg["user"], password=db_cfg["password"]
        )

    db = DBManager(
        dbname=db_cfg["dbname"],
        user=db_cfg["user"],
        password=db_cfg["password"],
    )

    # 3. Получаем данные из API и пишем в БД.
    adapter = SkyDataAdapter(config_path)
