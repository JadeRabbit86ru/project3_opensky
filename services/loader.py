"""Сервис сбора данных: оркестрирует API-клиенты и репозитории."""

import logging
from typing import Sequence

import requests

from api.base import BaseCountriesClient, BaseStatesClient
from config import DBConfig
from db.repository import AeroplanesRepository, CountriesRepository

logger = logging.getLogger(__name__)


class DataLoader:
    """Собирает данные о странах и самолётах и загружает их в PostgreSQL."""

    def __init__(
        self,
        config: DBConfig,
        nominatim: BaseCountriesClient,
        opensky: BaseStatesClient,
        countries: Sequence[str],
    ) -> None:
        """Инициализирует загрузчик зависимостями извне (DIP).

        :param config: параметры подключения к PostgreSQL.
        :param nominatim: клиент географических данных стран.
        :param opensky: клиент состояний воздушных судов.
        :param countries: список названий стран для наблюдения.
        """
        self._nominatim = nominatim
        self._opensky = opensky
        self._countries = countries
        self._countries_repo = CountriesRepository(config)
        self._aeroplanes_repo = AeroplanesRepository(config)

    def run(self) -> None:
        """Выполняет полный цикл сбора данных по всем странам."""
        for country in self._countries:
            self._load_country(country)

    def _load_country(self, country: str) -> None:
        """Загружает данные одной страны: координаты, затем самолёты её airspace.

        :param country: название страны на английском языке.
        """
        try:
            geo = self._nominatim.get_country_geo(country)
        except (requests.RequestException, ValueError) as error:
            logger.error("Не удалось получить координаты страны %s: %s", country, error)
            return
        country_id = self._countries_repo.upsert(geo)
        logger.info("Страна %s сохранена (country_id=%s)", geo.name, country_id)

        try:
            states = self._opensky.get_states_in_bbox(geo.lamin, geo.lomin, geo.lamax, geo.lomax)
        except requests.RequestException as error:
            logger.error("Не удалось получить самолёты для страны %s: %s", country, error)
            return
        saved = self._aeroplanes_repo.save_states(states, country_id)
        logger.info("Страна %s: сохранено самолётов: %s", country, saved)
