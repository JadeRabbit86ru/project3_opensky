"""Модуль с классом DBManager для чтения данных из PostgreSQL (psycopg2)."""

import logging
from typing import Any, Dict, List, Optional

from db.connection import connect
from psycopg2.extensions import connection
from psycopg2.extras import RealDictCursor

from config import DBConfig

logger = logging.getLogger(__name__)


class DBManager:
    """Класс для выполнения читающих запросов к базе данных проекта.

    Подключение создаётся лениво и переиспользуется между запросами.
    """

    def __init__(self, config: DBConfig) -> None:
        """Сохраняет конфигурацию подключения.

        :param config: параметры подключения к PostgreSQL.
        """
        self._config = config
        self._connection: Optional[connection] = None

    def __enter__(self) -> "DBManager":
        """Возвращает себя для использования в with-блоке.

        :return: текущий экземпляр DBManager.
        """
        return self

    def __exit__(self, *exc_info: Any) -> None:
        """Закрывает подключение при выходе из with-блока.

        :param exc_info: информация об исключении (если было).
        """
        self.close()

    def _get_connection(self) -> connection:
        """Возвращает активное подключение, создавая его при необходимости.

        :return: объект подключения psycopg2.
        """
        if self._connection is None or self._connection.closed:
            self._connection = connect(self._config)
        return self._connection

    def _fetch_all(self, query: str, params: Optional[tuple] = None) -> List[Dict[str, Any]]:
        """Выполняет SELECT-запрос и возвращает все строки списком словарей.

        :param query: текст SQL-запроса.
        :param params: параметры запроса (защита от SQL-инъекций).
        :return: список строк результата в виде словарей.
        """
        with self._get_connection().cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(query, params)
            return cursor.fetchall()

    def get_countries_and_aeroplanes_count(self) -> List[Dict[str, Any]]:
        """Возвращает список всех стран и количество самолётов в их воздушном пространстве.

        :return: список словарей {country, aeroplanes_count}.
        """
        query = """
            SELECT c.name                AS country,
                   COUNT(a.aeroplane_id) AS aeroplanes_count
            FROM countries c
            LEFT JOIN aeroplanes a ON a.country_id = c.country_id
            GROUP BY c.country_id, c.name
            ORDER BY aeroplanes_count DESC, c.name
        """
        return self._fetch_all(query)

    def get_all_aeroplanes(self) -> List[Dict[str, Any]]:
        """Возвращает список всех воздушных судов со всеми полями и страной.

        :return: список словарей с полной информацией о судах.
        """
        query = """
            SELECT a.icao24, a.callsign, a.origin_country,
                   a.latitude, a.longitude,
                   a.baro_altitude, a.geo_altitude,
                   a.on_ground, a.velocity, a.true_track, a.vertical_rate,
                   a.squawk, a.spi, a.position_source,
                   a.time_position, a.last_contact,
                   c.name AS country
            FROM aeroplanes a
            JOIN countries c ON c.country_id = a.country_id
            ORDER BY a.callsign NULLS LAST
        """
        return self._fetch_all(query)

    def get_avg_speed(self) -> Optional[float]:
        """Возвращает среднюю скорость по всем самолётам (м/с).

        :return: среднее значение velocity или None, если данных нет.
        """
        query = "SELECT AVG(velocity) AS avg_speed FROM aeroplanes"
        rows = self._fetch_all(query)
        if not rows or rows[0]["avg_speed"] is None:
            return None
        return float(rows[0]["avg_speed"])

    def get_aeroplanes_with_higher_speed(self) -> List[Dict[str, Any]]:
        """Возвращает самолёты, скорость которых выше средней по таблице.

        :return: список словарей с данными быстрых самолётов.
        """
        query = """
            SELECT a.icao24, a.callsign, a.velocity, c.name AS country
            FROM aeroplanes a
            JOIN countries c ON c.country_id = a.country_id
            WHERE a.velocity > (SELECT AVG(velocity) FROM aeroplanes)
            ORDER BY a.velocity DESC
        """
        return self._fetch_all(query)

    def get_aeroplanes_with_keyword(self, keyword: str) -> List[Dict[str, Any]]:
        """Возвращает самолёты, позывной которых содержит переданные символы.

        Пример: 'ACA' — самолёты авиакомпании Air Canada.

        :param keyword: поисковая подстрока позывного.
        :return: список словарей с найденными самолётами.
        """
        query = """
            SELECT a.icao24, a.callsign, a.velocity, a.latitude, a.longitude, c.name AS country
            FROM aeroplanes a
            JOIN countries c ON c.country_id = a.country_id
            WHERE a.callsign ILIKE %s
            ORDER BY a.callsign
        """
        return self._fetch_all(query, (f"%{keyword}%",))

    def close(self) -> None:
        """Закрывает подключение к базе данных."""
        if self._connection is not None and not self._connection.closed:
            self._connection.close()
        self._connection = None
