"""
Клиент API самолётов из OpenSky
"""

from abc import ABC
from abc import abstractmethod
from typing import Dict
from typing import List

import requests


class BaseAircraftClient(ABC):
    """
    Абстрактный клиент для получения данных о самолётах в заданной области.
    Определяет интерфейс: get_aircraft_in_area(bounds: dict) -> List[Dict].
    """

    @abstractmethod
    def get_aircraft_in_area(self, bounds: dict) -> List[Dict]:
        """
        Возвращает список самолётов в прямоугольной области (bounding box).

        Args:
            bounds (dict): границы области (min_lat, max_lat, min_lon, max_lon).

        Returns:
            List[Dict]: список словарей с данными о самолётах.
        """
        raise NotImplementedError


class OpenSkyAircraftClient(BaseAircraftClient):
    """
    Клиент для OpenSky Network API (https://opensky-network.org).
    Работает по координатам области (geo_box) и возвращает состояние самолётов.
    """

    def __init__(self, username: str, password: str):
        """
        Args:
            username (str): учётная запись OpenSky.
            password (str): пароль.
        """
        self.base_url = "https://opensky-network.org/api/states/all"
        self.auth = (username, password)

    def get_aircraft_in_area(self, bounds: dict) -> List[Dict]:
        """
        Запрашивает самолёты в прямоугольной области.

        Args:
            bounds (dict): словарь с ключами:
                           min_lat, max_lat, min_lon, max_lon.

        Returns:
            List[Dict]: список самолётов (каждый самолёт — dict).
        """
        params = {
            "lamin": bounds["min_lat"],
            "lamax": bounds["max_lat"],
            "lomin": bounds["min_lon"],
            "lomax": bounds["max_lon"],
        }

        response = requests.get(self.base_url, auth=self.auth, params=params)
        result_data = response.json()

        # Проверяем поле "states" JSON ответа, если None то ответ пуст возвращаем [].
        if not result_data.get("states"):
            return []

        # Сырой формат от OpenSky форматирует в удобный для дальнейшей работы вид.
        aircraft_list = []
        for state in result_data["states"]:
            if state is None:
                continue
            aircraft_list.append(
                {
                    "icao24": state[0],
                    "callsign": state[1].strip() if state[1] else None,
                    "country": state[2].strip() if state[2] else None,
                    "latitude": state[6],
                    "longitude": state[5],
                    "altitude": state[13],
                    "velocity": state[9],
                    "on_ground": state[8],
                }
            )

        return aircraft_list