from __future__ import annotations

from datetime import datetime, time

from sqlalchemy import (
    Boolean,
    DateTime,
    Double,
    Enum as SqlEnum,
    ForeignKey,
    Integer,
    String,
    Time,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from src.domain.wind_direction import WindDirection


class Base(DeclarativeBase):
    pass


class WeatherObservation(Base):
    __tablename__ = "weather_observations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)

    country: Mapped[str] = mapped_column(String(100), nullable=False)
    location_name: Mapped[str] = mapped_column(String(150), nullable=False)

    latitude: Mapped[float] = mapped_column(Double, nullable=False)
    longitude: Mapped[float] = mapped_column(Double, nullable=False)
    timezone: Mapped[str | None] = mapped_column(String(100), nullable=True)

    last_updated: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    sunrise: Mapped[time | None] = mapped_column(Time, nullable=True)

    temperature_celsius: Mapped[float | None] = mapped_column(Double, nullable=True)

    wind: Mapped["WindDetails"] = relationship(
        back_populates="weather",
        uselist=False,
        cascade="all, delete-orphan",
    )


class WindDetails(Base):
    __tablename__ = "wind_details"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)

    weather_observation_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("weather_observations.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )

    wind_mph: Mapped[float | None] = mapped_column(Double, nullable=True)
    wind_kph: Mapped[float | None] = mapped_column(Double, nullable=True)
    wind_degree: Mapped[int | None] = mapped_column(Integer, nullable=True)

    wind_direction: Mapped[WindDirection | None] = mapped_column(
        SqlEnum(
            WindDirection,
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
            native_enum=False,
            length=3,
        ),
        nullable=True,
    )

    gust_mph: Mapped[float | None] = mapped_column(Double, nullable=True)
    gust_kph: Mapped[float | None] = mapped_column(Double, nullable=True)

    safe_to_go_out: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    weather: Mapped[WeatherObservation] = relationship(back_populates="wind")