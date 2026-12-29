from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Float, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.data.db import Base


class HourlyWeather(Base):
    __tablename__ = "hourly_weather"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, unique=True, index=True, nullable=False)  # datetime iz CSV-a

    temp: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    feelslike: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    dew: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    humidity: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    precip: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    precipprob: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    preciptype: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    snow: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    snowdepth: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    windgust: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    windspeed: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    winddir: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    sealevelpressure: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    cloudcover: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    visibility: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    solarradiation: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    solarenergy: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    uvindex: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    severerisk: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    conditions: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)

    source_file: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)