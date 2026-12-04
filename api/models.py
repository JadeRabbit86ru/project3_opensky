"""DTO-модели данных, получаемых из внешних API."""

from dataclasses import dataclass
from typing import List, Optional


@dataclass(frozen=True)
class CountryGeo:
    """Географические данные страны, полученные от Nominatim."""

    name: str
    latitude: float
    longitude: float
    lamin: float  # минимальная широта границы
    lamax: float  # максимальная широта границы
    lomin: float  # минимальная долгота границы
    lomax: float  # максимальная долгота границы


@dataclass(frozen=True)
class AeroplaneState:
    """Состояние воздушного судна (строка ответа /states/all OpenSky)."""

    icao24: str
    callsign: Optional[str]
    origin_country: Optional[str]
    time_position: Optional[int]
    last_contact: Optional[int]
    longitude: Optional[float]
    latitude: Optional[float]
    baro_altitude: Optional[float]
    on_ground: bool
    velocity: Optional[float]
    true_track: Optional[float]
    vertical_rate: Optional[float]
    geo_altitude: Optional[float]
    squawk: Optional[str]
    spi: bool
    position_source: Optional[int]

    @classmethod
    def from_api_row(cls, row: List) -> "AeroplaneState":
        """Создаёт объект из массива значений ответа OpenSky API.

        :param row: список из 17 элементов (state vector).
        :return: состояние воздушного судна.
        """
        return cls(
            icao24=row[0],
            callsign=row[1].strip() if row[1] else None,
            origin_country=row[2],
            time_position=row[3],
            last_contact=row[4],
            longitude=row[5],
            latitude=row[6],
            baro_altitude=row[7],
            on_ground=bool(row[8]),
            velocity=row[9],
            true_track=row[10],
            vertical_rate=row[11],
            geo_altitude=row[13],
            squawk=row[14],
            spi=bool(row[15]),
            position_source=row[16],
        )
