"""Модуль создания базы данных и таблиц PostgreSQL."""

import logging

from psycopg2 import sql
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

from config import DBConfig
from db.connection import connection_context

logger = logging.getLogger(__name__)

CREATE_TABLES_QUERY = """
CREATE TABLE IF NOT EXISTS countries (
    country_id SERIAL PRIMARY KEY,
    name       VARCHAR(100)  NOT NULL UNIQUE,
    latitude   NUMERIC(9, 6) NOT NULL,
    longitude  NUMERIC(9, 6) NOT NULL,
    lamin      NUMERIC(9, 6) NOT NULL,
    lamax      NUMERIC(9, 6) NOT NULL,
    lomin      NUMERIC(9, 6) NOT NULL,
    lomax      NUMERIC(9, 6) NOT NULL
);

CREATE TABLE IF NOT EXISTS aeroplanes (
    aeroplane_id    SERIAL PRIMARY KEY,
    icao24          VARCHAR(8)     NOT NULL,
    callsign        VARCHAR(32),
    origin_country  VARCHAR(100),
    time_position   TIMESTAMP,
    last_contact    TIMESTAMP,
    longitude       NUMERIC(9, 6),
    latitude        NUMERIC(9, 6),
    baro_altitude   NUMERIC(10, 2),
    on_ground       BOOLEAN        NOT NULL,
    velocity        NUMERIC(10, 2),
    true_track      NUMERIC(6, 2),
    vertical_rate   NUMERIC(10, 2),
    geo_altitude    NUMERIC(10, 2),
    squawk          VARCHAR(4),
    spi             BOOLEAN        NOT NULL,
    position_source SMALLINT,
    country_id      INTEGER        NOT NULL REFERENCES countries (country_id) ON DELETE CASCADE,
    UNIQUE (icao24, country_id)
);

CREATE INDEX IF NOT EXISTS idx_aeroplanes_callsign ON aeroplanes (callsign);
CREATE INDEX IF NOT EXISTS idx_aeroplanes_velocity ON aeroplanes (velocity);
"""


def ensure_database(config: DBConfig) -> None:
    """Создаёт базу данных, если она ещё не существует.

    :param config: параметры подключения (имя БД берётся из config.dbname).
    """
    with connection_context(config, dbname="postgres") as conn:
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        with conn.cursor() as cursor:
            cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (config.dbname,))
            if cursor.fetchone() is None:
                cursor.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(config.dbname)))
                logger.info("Создана база данных %s", config.dbname)


def create_tables(config: DBConfig) -> None:
    """Создаёт таблицы countries и aeroplanes, если они не существуют.

    :param config: параметры подключения к целевой базе данных.
    """
    with connection_context(config) as conn:
        with conn.cursor() as cursor:
            cursor.execute(CREATE_TABLES_QUERY)
    logger.info("Таблицы countries и aeroplanes готовы")
