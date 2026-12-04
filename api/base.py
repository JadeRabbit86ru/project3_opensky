"""Абстрактные интерфейсы клиентов API.

Позволяют сервису загрузки зависеть от абстракций, а не от конкретных
реализаций (принцип DIP), и заменять клиенты без изменения кода (OCP).
"""

from abc import ABC, abstractmethod
from typing import List

from api.models import AeroplaneState, CountryGeo


class BaseCountriesClient(ABC):
    """Интерфейс клиента получения географических данных стран."""

    @abstractmethod
    def get_country_geo(self, country_name: str) -> CountryGeo:
        """Возвращает географические данные страны.

        :param country_name: название страны на английском языке.
        :return: объект с координатами и границами страны.
        """


class BaseStatesClient(ABC):
    """Интерфейс клиента получения состояний воздушных судов."""

    @abstractmethod
    def get_states_in_bbox(self, lamin: float, lomin: float, lamax: float, lomax: float) -> List[AeroplaneState]:
        """Возвращает воздушные суда в заданном ограничивающем прямоугольнике.

        :param lamin: минимальная широта.
        :param lomin: минимальная долгота.
        :param lamax: максимальная широта.
        :param lomax: максимальная долгота.
        :return: список состояний воздушных судов.
        """
