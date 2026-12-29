from datetime import datetime
from typing import Any, Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.data.models import HourlyWeather
from app.data.repositories._upsert import batch_upsert

WEATHER_UPDATE_COLS = [
    "temp",
    "feelslike",
    "dew",
    "humidity",
    "precip",
    "precipprob",
    "preciptype",
    "snow",
    "snowdepth",
    "windgust",
    "windspeed",
    "winddir",
    "sealevelpressure",
    "cloudcover",
    "visibility",
    "solarradiation",
    "solarenergy",
    "uvindex",
    "severerisk",
    "conditions",
    "source_file",
]


class WeatherRepository:
    def __init__(self, db: Session) -> None:
        self.db = db
    
    #batch writing data and batch size is 2000
    def upsert_many(self, rows: list[dict[str, Any]], batch_size: int = 2000) -> int:
        return batch_upsert(
            db=self.db,
            model=HourlyWeather,
            rows=rows,
            conflict_cols=["timestamp"],
            update_cols=WEATHER_UPDATE_COLS,
            batch_size=batch_size,
        )

    #reading data based on start and end date
    def get_range(self, start: datetime, end: datetime) -> list[HourlyWeather]:
        stmt = (
            select(HourlyWeather)
            .where(HourlyWeather.timestamp >= start, HourlyWeather.timestamp <= end)
            .order_by(HourlyWeather.timestamp.asc())
        )
        return list(self.db.scalars(stmt).all())

    def get_all(self) -> list[HourlyWeather]:
        stmt = select(HourlyWeather).order_by(HourlyWeather.timestamp.asc())
        return list(self.db.scalars(stmt).all())

    def get_latest_timestamp(self) -> Optional[datetime]:
        stmt = select(func.max(HourlyWeather.timestamp))
        return self.db.scalar(stmt)

    def count(self) -> int:
        stmt = select(func.count(HourlyWeather.id))
        return int(self.db.scalar(stmt) or 0)