"""
Класс NominatimGeocoder по одному названию страны читает из API данные.
Так он остаётся автономным.
"""

from abc import ABC
from abc import abstractmethod
from typing import Any, Dict, Union

import requests

ParamsValue = Union[str, int, float]


class BaseGeocoder(ABC):
    """
    Абстрактный класс для получения координат страны из внешнего API.
    Определяет интерфейс: get_country_bounds(country_name: str) -> dict.
    """

    @abstractmethod
    def get_country_bounds(self, country_name: str) -> Dict[str, float]:
        """
        Для заданной страны возвращает границы (bounding box)
        в виде dict с ключами: min_lat, max_lat, min_lon, max_lon.
        """
        raise NotImplementedError


class NominatimGeocoder(BaseGeocoder):
    """
    Реализация геокодера через Nominatim (nominatim.openstreetmap.org).
    Читает список стран из config.ini, но метод get_country_bounds
    работает автономно (принимает строку с названием страны).
    """

    def __init__(self, config_path: str = "config/config.ini") -> None:
        self.config_path = config_path
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "KURSOVAYA_3/1.0"})

    def get_country_bounds(self, country_name: str) -> Dict[str, float]:
        """
        Запрашивает у Nominatim границы страны и возвращает как dict.
        """
        url = "https://nominatim.openstreetmap.org/search"
        params: Dict[str, Any] = {
            "country": country_name,
            "format": "json",
            "polygon_geojson": 0,  # не нужен geojson
        }

        response = self.session.get(url, params=params)
        result_data: Any = response.json()

        if not result_data:
            raise ValueError(f"Country '{country_name}' not found in Nominatim.")

        geo_box = result_data[0]["boundingbox"]
        return {
            "min_lat": float(geo_box[0]),
            "max_lat": float(geo_box[1]),
            "min_lon": float(geo_box[2]),
            "max_lon": float(geo_box[3]),
        }
