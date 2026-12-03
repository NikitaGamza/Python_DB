from src.db_create import db_create, create_tables_db
import os
from configparser import ConfigParser

def load_countries_from_config(config_path: str) -> list:
    """
    Функция чтения данных из config/config.ini читает
    секцию [app] и возвращает словарь данных со странами.
    """
    config = ConfigParser()  # Пустой объект ConfigParser.
    config.read(config_path)  # Запись данных в объект.
    countries_str = config.get("app", "countries")  # Читает секцию [app].
    result = [c.strip() for c in countries_str.split(",") if c.strip()]  # Разделяем строку для преобразования в лист.

    return result

def ask_country(default_countries: list) -> list:
    """Функция ввода локаций для поиска самолётов в них."""
    user_input = input(
        f"Введите страны через запятую (Enter — ввод стран(ы) из config.ini: {', '.join(default_countries)}): "
    ).strip()
    if not user_input:

        return default_countries
    new_countries: list = [c.strip() for c in user_input.split(",") if c.strip()]  # Преобразуем str -> list.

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