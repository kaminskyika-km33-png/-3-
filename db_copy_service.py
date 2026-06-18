from sqlalchemy import select
from sqlalchemy.orm import joinedload

from src.infrastructure.db import create_session_factory
from src.infrastructure.orm_models import WeatherObservation, WindDetails


def clone_observation(source: WeatherObservation) -> WeatherObservation:
    target = WeatherObservation(
        id=source.id,
        country=source.country,
        location_name=source.location_name,
        latitude=source.latitude,
        longitude=source.longitude,
        timezone=source.timezone,
        last_updated=source.last_updated,
        sunrise=source.sunrise,
        temperature_celsius=source.temperature_celsius,
    )

    if source.wind is not None:
        target.wind = WindDetails(
            id=source.wind.id,
            weather_observation_id=source.wind.weather_observation_id,
            wind_mph=source.wind.wind_mph,
            wind_kph=source.wind.wind_kph,
            wind_degree=source.wind.wind_degree,
            wind_direction=source.wind.wind_direction,
            gust_mph=source.wind.gust_mph,
            gust_kph=source.wind.gust_kph,
            safe_to_go_out=source.wind.safe_to_go_out,
        )

    return target


def copy_database(source_url: str, target_url: str, batch_size: int = 1000) -> int:
    SourceSession = create_session_factory(source_url)
    TargetSession = create_session_factory(target_url)

    copied_count = 0

    with SourceSession() as source_session, TargetSession() as target_session:
        stmt = (
            select(WeatherObservation)
            .options(joinedload(WeatherObservation.wind))
            .order_by(WeatherObservation.country, WeatherObservation.location_name)
        )

        observations = source_session.execute(stmt).scalars().unique()

        batch = []

        for source_observation in observations:
            batch.append(clone_observation(source_observation))

            if len(batch) >= batch_size:
                target_session.add_all(batch)
                target_session.commit()
                copied_count += len(batch)
                batch.clear()

        if batch:
            target_session.add_all(batch)
            target_session.commit()
            copied_count += len(batch)

    return copied_count