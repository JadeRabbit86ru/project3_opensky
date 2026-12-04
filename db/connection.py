"""Модуль создания подключений к PostgreSQL."""

from contextlib import contextmanager
from typing import Iterator, Optional

import psycopg2
from psycopg2.extensions import connection

from config import DBConfig


def connect(config: DBConfig, dbname: Optional[str] = None) -> connection:
    """Открывает подключение к PostgreSQL.

    :param config: параметры подключения.
    :param dbname: имя БД; по умолчанию — из конфигурации.
    :return: объект подключения psycopg2.
    """
    return psycopg2.connect(
        host=config.host,
        port=config.port,
        dbname=dbname or config.dbname,
        user=config.user,
        password=config.password,
    )


@contextmanager
def connection_context(config: DBConfig, dbname: Optional[str] = None) -> Iterator[connection]:
    """Контекст-менеджер подключения: commit при успехе, rollback при ошибке, всегда close.

    :param config: параметры подключения.
    :param dbname: имя БД; по умолчанию — из конфигурации.
    :return: генератор с открытым подключением.
    """
    conn = connect(config, dbname)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
