from __future__ import annotations

import argparse
import os
from datetime import date

from dotenv import load_dotenv
from sqlalchemy import select, func

from src.application.db_copy_service import copy_database
from src.application.import_weather_service import import_weather_csv
from src.application.query_weather_service import get_weather_by_country_and_date
from src.infrastructure.db import create_session_factory
from src.infrastructure.orm_models import WeatherObservation, WindDetails


def print_weather(rows: list[WeatherObservation]) -> None:
    if not rows:
        print("Нічого не знайдено.")
        return

    for item in rows:
        wind = item.wind

        print("=" * 80)
        print(f"Country: {item.country}")
        print(f"Location: {item.location_name}")
        print(f"Coordinates: {item.latitude}, {item.longitude}")
        print(f"Timezone: {item.timezone}")
        print(f"Last updated: {item.last_updated}")
        print(f"Sunrise: {item.sunrise}")
        print(f"Temperature, C: {item.temperature_celsius}")

        if wind:
            print(f"Wind mph: {wind.wind_mph}")
            print(f"Wind kph: {wind.wind_kph}")
            print(f"Wind degree: {wind.wind_degree}")
            print(f"Wind direction: {wind.wind_direction.value if wind.wind_direction else None}")
            print(f"Gust mph: {wind.gust_mph}")
            print(f"Gust kph: {wind.gust_kph}")
            print(f"Safe to go out: {wind.safe_to_go_out}")


def command_import(args) -> None:
    SessionFactory = create_session_factory(args.db_url)

    with SessionFactory() as session:
        count = import_weather_csv(session, args.file)

    print(f"Imported rows: {count}")


def command_query(args) -> None:
    SessionFactory = create_session_factory(args.db_url)

    target_date = date.fromisoformat(args.date)

    only_safe = None
    if args.only_safe:
        only_safe = True
    elif args.only_unsafe:
        only_safe = False

    with SessionFactory() as session:
        rows = get_weather_by_country_and_date(
            session=session,
            country=args.country,
            target_date=target_date,
            only_safe=only_safe,
        )

    print_weather(rows)


def command_copy_db(args) -> None:
    count = copy_database(
        source_url=args.source_db_url,
        target_url=args.target_db_url,
    )

    print(f"Copied rows: {count}")


def command_count(args) -> None:
    SessionFactory = create_session_factory(args.db_url)

    with SessionFactory() as session:
        weather_count = session.scalar(select(func.count()).select_from(WeatherObservation))
        wind_count = session.scalar(select(func.count()).select_from(WindDetails))

    print(f"weather_observations: {weather_count}")
    print(f"wind_details: {wind_count}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Weather layered architecture app")

    parser.add_argument(
        "--db-url",
        default=os.getenv("DATABASE_URL"),
        help="SQLAlchemy database URL",
    )

    subparsers = parser.add_subparsers(required=True)

    import_parser = subparsers.add_parser("import")
    import_parser.add_argument("--file", required=True)
    import_parser.set_defaults(func=command_import)

    query_parser = subparsers.add_parser("query")
    query_parser.add_argument("--country", required=True)
    query_parser.add_argument("--date", required=True, help="YYYY-MM-DD")
    query_parser.add_argument("--only-safe", action="store_true")
    query_parser.add_argument("--only-unsafe", action="store_true")
    query_parser.set_defaults(func=command_query)

    copy_parser = subparsers.add_parser("copy-db")
    copy_parser.add_argument("--source-db-url", required=True)
    copy_parser.add_argument("--target-db-url", required=True)
    copy_parser.set_defaults(func=command_copy_db)

    count_parser = subparsers.add_parser("count")
    count_parser.set_defaults(func=command_count)

    return parser


def main() -> None:
    load_dotenv()

    parser = build_parser()
    args = parser.parse_args()

    if not getattr(args, "db_url", None) and not hasattr(args, "source_db_url"):
        parser.error("Provide --db-url or set DATABASE_URL in .env")

    args.func(args)


if __name__ == "__main__":
    main()