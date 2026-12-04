"""Точка входа проекта.

Собирает данные из Nominatim и OpenSky, загружает их в PostgreSQL
и выводит отчёты через методы класса DBManager.
"""

import logging
import os
from typing import Any, Dict, List

from api.nominatim import NominatimClient
from api.opensky import OpenSkyClient
from config import COUNTRIES, DBConfig
from db.db_manager import DBManager
from db.schema import create_tables, ensure_database
from services.loader import DataLoader

logger = logging.getLogger(__name__)


def _speed_text(value: Any) -> str:
    """Форматирует скорость для вывода; None превращает в 'н/д'.

    :param value: значение скорости из БД.
    :return: строковое представление скорости.
    """
    return f"{value:.2f}" if value is not None else "н/д"


def print_report(db: DBManager, keyword: str = "RYR") -> None:
    """Печатает результаты всех методов DBManager.

    :param db: экземпляр менеджера чтения из БД.
    :param keyword: подстрока позывного для поискового отчёта.
    """
    counts: List[Dict[str, Any]] = db.get_countries_and_aeroplanes_count()
    print("\n--- Страны и количество самолётов в их воздушном пространстве ---")
    for row in counts:
        print(f"{row['country']:<20} | {row['aeroplanes_count']:>4} самолётов")

    all_planes = db.get_all_aeroplanes()
    print(f"\n--- Все воздушные суда (всего {len(all_planes)}, показаны первые 10) ---")
    for row in all_planes[:10]:
        print(
            f"{(row['callsign'] or '-'):<12} | {row['icao24']:<8} | {row['country']:<15} | v = {_speed_text(row['velocity'])} м/с"
        )

    avg = db.get_avg_speed()
    print(f"\n--- Средняя скорость самолётов: {_speed_text(avg)} м/с ---")

    faster = db.get_aeroplanes_with_higher_speed()
    print(f"\n--- Самолёты со скоростью выше средней (всего {len(faster)}, показаны первые 10) ---")
    for row in faster[:10]:
        print(f"{(row['callsign'] or '-'):<12} | v = {_speed_text(row['velocity'])} м/с | {row['country']}")

    found = db.get_aeroplanes_with_keyword(keyword)
    print(f"\n--- Поиск по позывному '{keyword}' (всего {len(found)}, показаны первые 10) ---")
    for row in found[:10]:
        print(f"{row['callsign']:<12} | {row['icao24']:<8} | {row['country']}")


def main() -> None:
    """Запускает полный цикл проекта: сбор, загрузка в БД, отчёты."""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    config = DBConfig()
    ensure_database(config)
    create_tables(config)

    loader = DataLoader(config, NominatimClient(), OpenSkyClient(), COUNTRIES)
    loader.run()

    keyword = os.getenv("REPORT_KEYWORD", "RYR")
    with DBManager(config) as db:
        print_report(db, keyword)


if __name__ == "__main__":
    main()
