"""Клиент API OpenSky Network.

Документация: https://openskynetwork.github.io/opensky-api/rest.html
"""

import os
import time
from typing import List, Optional

import requests

from api.base import BaseStatesClient
from api.models import AeroplaneState


class OpenSkyClient(BaseStatesClient):
    """Клиент OpenSky: отвечает только за получение состояний судов (SRP)."""

    BASE_URL = "https://opensky-network.org/api"
    REQUEST_DELAY = 1.0  # вежливая пауза между запросами

    def __init__(
        self,
        timeout: int = 20,
        username: Optional[str] = os.getenv("OPENSKY_USERNAME"),
        password: Optional[str] = os.getenv("OPENSKY_PASSWORD"),
    ) -> None:
        """Инициализирует клиент; опционально — с учётными данными OpenSky.

        :param timeout: таймаут запросов в секундах.
        :param username: логин OpenSky (повышает лимиты анонимного доступа).
        :param password: пароль OpenSky.
        """
        self._timeout = timeout
        self._session = requests.Session()
        if username and password:
            self._session.auth = (username, password)

    def get_states_in_bbox(self, lamin: float, lomin: float, lamax: float, lomax: float) -> List[AeroplaneState]:
        """Возвращает воздушные суда внутри заданного bounding box.

        :param lamin: минимальная широта.
        :param lomin: минимальная долгота.
        :param lamax: максимальная широта.
        :param lomax: максимальная долгота.
        :return: список состояний воздушных судов.
        :raises requests.HTTPError: если API вернул ошибку.
        """
        time.sleep(self.REQUEST_DELAY)
        params = {"lamin": lamin, "lomin": lomin, "lamax": lamax, "lomax": lomax}
        response = self._session.get(f"{self.BASE_URL}/states/all", params=params, timeout=self._timeout)
        response.raise_for_status()
        rows = response.json().get("states") or []
        return [AeroplaneState.from_api_row(row) for row in rows]
