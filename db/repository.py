"""Репозитории записи данных в таблицы (чтение отделено — в DBManager, SRP)."""

from datetime import datetime, timezone
from typing import Iterable, Optional, Tuple

from psycopg2.extras import execute_values

from api.models import AeroplaneState, CountryGeo
from config import DBConfig
from db.connection import connection_context


def _to_utc_naive(timestamp: Optional[int]) -> Optional[datetime]:
    """Конвертирует Unix-время в naive-UTC datetime для TIMESTAMP WITHOUT TIME ZONE.

    :param timestamp: метка времени Unix или None.
    :return: объект datetime в UTC или None.
    """
    if timestamp is None:
        return None
    return datetime.fromtimestamp(timestamp, tz=timezone.utc).replace(tzinfo=None)


class CountriesRepository:
    """Репозиторий записи данных в таблицу countries."""

    UPSERT_QUERY = """
        INSERT INTO countries (name, latitude, longitude, lamin, lamax, lomin, lomax)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (name) DO UPDATE SET
            latitude  = EXCLUDED.latitude,
            longitude = EXCLUDED.longitude,
            lamin     = EXCLUDED.lamin,
            lamax     = EXCLUDED.lamax,
            lomin     = EXCLUDED.lomin,
            lomax     = EXCLUDED.lomax
        RETURNING country_id
    """

    def __init__(self, config: DBConfig) -> None:
        """Сохраняет конфигурацию подключения.

        :param config: параметры подключения к PostgreSQL.
        """
        self._config = config

    def upsert(self, geo: CountryGeo) -> int:
        """Вставляет или обновляет страну и возвращает её идентификатор.

        :param geo: географические данные страны.
        :return: country_id сохранённой страны.
        """
        with connection_context(self._config) as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    self.UPSERT_QUERY,
                    (geo.name, geo.latitude, geo.longitude, geo.lamin, geo.lamax, geo.lomin, geo.lomax),
                )
                return cursor.fetchone()[0]


class AeroplanesRepository:
    """Репозиторий записи данных в таблицу aeroplanes."""

    UPSERT_QUERY = """
        INSERT INTO aeroplanes (
            icao24, callsign, origin_country, time_position, last_contact,
            longitude, latitude, baro_altitude, on_ground, velocity,
            true_track, vertical_rate, geo_altitude, squawk, spi,
            position_source, country_id
        ) VALUES %s
        ON CONFLICT (icao24, country_id) DO UPDATE SET
            callsign        = EXCLUDED.callsign,
            origin_country  = EXCLUDED.origin_country,
            time_position   = EXCLUDED.time_position,
            last_contact    = EXCLUDED.last_contact,
            longitude       = EXCLUDED.longitude,
            latitude        = EXCLUDED.latitude,
            baro_altitude   = EXCLUDED.baro_altitude,
            on_ground       = EXCLUDED.on_ground,
            velocity        = EXCLUDED.velocity,
            true_track      = EXCLUDED.true_track,
            vertical_rate   = EXCLUDED.vertical_rate,
            geo_altitude    = EXCLUDED.geo_altitude,
            squawk          = EXCLUDED.squawk,
            spi             = EXCLUDED.spi,
            position_source = EXCLUDED.position_source
    """

    def __init__(self, config: DBConfig) -> None:
        """Сохраняет конфигурацию подключения.

        :param config: параметры подключения к PostgreSQL.
        """
        self._config = config

    def save_states(self, states: Iterable[AeroplaneState], country_id: int) -> int:
        """Сохраняет состояния судов для страны (повторный запуск обновляет данные).

        :param states: состояния воздушных судов.
        :param country_id: идентификатор страны, в чьём airspace найдены суда.
        :return: количество сохранённых строк.
        """
        rows = [self._state_to_row(state, country_id) for state in states]
        if not rows:
            return 0
        with connection_context(self._config) as conn:
            with conn.cursor() as cursor:
                execute_values(cursor, self.UPSERT_QUERY, rows, page_size=100)
        return len(rows)

    @staticmethod
    def _state_to_row(state: AeroplaneState, country_id: int) -> Tuple:
        """Преобразует состояние судна в кортеж для вставки в таблицу.

        :param state: состояние воздушного судна.
        :param country_id: идентификатор страны.
        :return: кортеж значений строки таблицы aeroplanes.
        """
        return (
            state.icao24,
            state.callsign,
            state.origin_country,
            _to_utc_naive(state.time_position),
            _to_utc_naive(state.last_contact),
            state.longitude,
            state.latitude,
            state.baro_altitude,
            state.on_ground,
            state.velocity,
            state.true_track,
            state.vertical_rate,
            state.geo_altitude,
            state.squawk,
            state.spi,
            state.position_source,
            country_id,
        )
