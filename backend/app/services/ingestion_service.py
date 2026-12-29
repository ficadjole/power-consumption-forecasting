from io import BytesIO
from pathlib import Path
from typing import Any, Union

import pandas as pd
from sqlalchemy.orm import Session

from app.data.repositories import LoadRepository, WeatherRepository
from app.services.preprocessing import (
    clean_and_aggregate_load,
    clean_weather,
    df_to_records,
)


class IngestionService:
    def __init__(self, db: Session) -> None:
        self.load_repo = LoadRepository(db)
        self.weather_repo = WeatherRepository(db)

    def ingest_load_csv(
        self,
        source: Union[bytes, str, Path],
        source_file: str,
    ) -> dict[str, Any]:
        raw_df = self._read_csv(source)
        hourly_df = clean_and_aggregate_load(raw_df)
        records = df_to_records(hourly_df, source_file=source_file)

        count = self.load_repo.upsert_many(records)
        return self._build_summary(source_file, count, hourly_df)

    def ingest_weather_csv(
        self,
        source: Union[bytes, str, Path],
        source_file: str,
    ) -> dict[str, Any]:
        raw_df = self._read_csv(source)
        weather_df = clean_weather(raw_df)
        records = df_to_records(weather_df, source_file=source_file)

        count = self.weather_repo.upsert_many(records)
        return self._build_summary(source_file, count, weather_df)

    @staticmethod
    def _read_csv(source: Union[bytes, str, Path]) -> pd.DataFrame:
        if isinstance(source, bytes):
            return pd.read_csv(BytesIO(source))
        return pd.read_csv(source)

    @staticmethod
    def _build_summary(source_file: str, count: int, df: pd.DataFrame) -> dict[str, Any]:
        return {
            "source_file": source_file,
            "rows_ingested": count,
            "start": df["timestamp"].min().isoformat() if not df.empty else None,
            "end": df["timestamp"].max().isoformat() if not df.empty else None,
        }