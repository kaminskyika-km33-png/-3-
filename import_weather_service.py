from __future__ import annotations

import uuid
from datetime import datetime, time
from pathlib import Path

import pandas as pd
from sqlalchemy.orm import Session

from src.domain.wind_direction import WindDirection
from src.infrastructure.orm_models import WeatherObservation, WindDetails
from src.infrastructure.weather_repository import WeatherRepository


REQUIRED_COLUMNS = [
    "country",
    "location_name",
    "latitude",
    "longitude",
    "timezone",
    "last_updated",
    "sunrise",
    "temperature_celsius",
    "wind_mph",
    "wind_kph",
    "wind_degree",
    "wind_direction",
    "gust_mph",
    "gust_kph",
]


def to_float(value) -> float | None:
    if pd.isna(value):
        return None
    return float(value)


def to_int(value) -> int | None:
    if pd.isna(value):
        return None
    return int(value)


def parse_datetime(value) -> datetime:
    return pd.to_datetime(value).to_pydatetime()


def parse_time(value) -> time | None:
    if pd.isna(value):
        return None

    text = str(value).strip()

    for fmt in ("%I:%M %p", "%H:%M:%S", "%H:%M"):
        try:
            return datetime.strptime(text, fmt).time()
        except ValueError:
            pass

    return pd.to_datetime(text).time()


def parse_wind_direction(value) -> WindDirection | None:
    if pd.isna(value):
        return None

    text = str(value).strip().upper()

    try:
        return WindDirection(text)
    except ValueError:
        return None


def calculate_safe_to_go_out(wind_kph: float | None, gust_kph: float | None) -> bool:
    if wind_kph is None or gust_kph is None:
        return False

    return wind_kph <= 39 and gust_kph <= 62


def row_to_observation(row) -> WeatherObservation:
    observation_id = str(uuid.uuid4())

    last_updated = parse_datetime(row["last_updated"])
    wind_kph = to_float(row["wind_kph"])
    gust_kph = to_float(row["gust_kph"])

    weather = WeatherObservation(
        id=observation_id,
        country=str(row["country"]),
        location_name=str(row["location_name"]),
        latitude=to_float(row["latitude"]),
        longitude=to_float(row["longitude"]),
        timezone=None if pd.isna(row["timezone"]) else str(row["timezone"]),
        last_updated=last_updated,
        sunrise=parse_time(row["sunrise"]),
        temperature_celsius=to_float(row["temperature_celsius"]),
    )

    weather.wind = WindDetails(
        id=observation_id,
        weather_observation_id=observation_id,
        wind_mph=to_float(row["wind_mph"]),
        wind_kph=wind_kph,
        wind_degree=to_int(row["wind_degree"]),
        wind_direction=parse_wind_direction(row["wind_direction"]),
        gust_mph=to_float(row["gust_mph"]),
        gust_kph=gust_kph,
        safe_to_go_out=calculate_safe_to_go_out(wind_kph, gust_kph),
    )

    return weather


def import_weather_csv(
    session: Session,
    csv_path: str | Path,
    batch_size: int = 1000,
    skip_existing: bool = True,
) -> int:
    csv_path = Path(csv_path)
    repository = WeatherRepository(session)

    imported_count = 0

    for chunk in pd.read_csv(csv_path, usecols=REQUIRED_COLUMNS, chunksize=batch_size):
        observations: list[WeatherObservation] = []

        for _, row in chunk.iterrows():
            observation = row_to_observation(row)

            if skip_existing and repository.exists(
                observation.country,
                observation.location_name,
                observation.last_updated,
            ):
                continue

            observations.append(observation)

        repository.save_many(observations)
        session.commit()
        imported_count += len(observations)

    return imported_count