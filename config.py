"""Модуль конфигурации проекта.

Содержит параметры подключения к PostgreSQL и список стран,
за воздушным пространством которых ведётся наблюдение.
"""

import os
from dataclasses import dataclass
from typing import Tuple


@dataclass(frozen=True)
class DBConfig:
    """Параметры подключения к PostgreSQL.

    Значения читаются из переменных окружения, чтобы не хранить
    пароли в исходном коде.
    """

    host: str = os.getenv("DB_HOST", "localhost")
    port: int = int(os.getenv("DB_PORT", "5432"))
    dbname: str = os.getenv("DB_NAME", "sky_monitor")
    user: str = os.getenv("DB_USER", "postgres")
    password: str = os.getenv("DB_PASSWORD", "postgres")


# 10 стран.
COUNTRIES: Tuple[str, ...] = (
    "Germany",
    "Poland",
    "Czech Republic",
    "Slovakia",
    "Austria",
    "Switzerland",
    "Netherlands",
    "Belgium",
    "Hungary",
    "Italy",
)
