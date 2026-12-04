"""Клиент API Nominatim (геокодинг OpenStreetMap).

Документация: https://nominatim.org/release-docs/latest/api/Overview/
"""

import time

import requests

from api.base import BaseCountriesClient
from api.models import CountryGeo


class NominatimClient(BaseCountriesClient):
    """Клиент Nominatim: отвечает только за географические данные (SRP)."""

    BASE_URL = "https://nominatim.openstreetmap.org"
    REQUEST_DELAY = 1.0  # политика использования: не более 1 запроса в секунду

    def __init__(self, user_agent: str = "sky-monitor-student-project/1.0", timeout: int = 15) -> None:
        """Инициализирует клиент.

        :param user_agent: подпись приложения (обязательна политикой Nominatim).
        :param timeout: таймаут запросов в секундах.
        """
        self._timeout = timeout
        self._session = requests.Session()
        self._session.headers.update({"User-Agent": user_agent, "Accept": "application/json"})

    def get_country_geo(self, country_name: str) -> CountryGeo:
        """Возвращает координаты центра и границы страны.

        :param country_name: название страны на английском языке.
        :return: объект с географическими данными страны.
        :raises ValueError: если страна не найдена.
        :raises requests.HTTPError: если API вернул ошибку.
        """
        time.sleep(self.REQUEST_DELAY)
        params = {"q": country_name, "format": "jsonv2", "limit": 1}
        response = self._session.get(f"{self.BASE_URL}/search", params=params, timeout=self._timeout)
        response.raise_for_status()
        places = response.json()
        if not places:
            raise ValueError(f"Nominatim не нашёл страну: {country_name}")
        place = places[0]
        south, north, west, east = (float(value) for value in place["boundingbox"])
        return CountryGeo(
            name=country_name,
            latitude=float(place["lat"]),
            longitude=float(place["lon"]),
            lamin=south,
            lamax=north,
            lomin=west,
            lomax=east,
        )
