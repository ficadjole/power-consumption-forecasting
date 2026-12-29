from datetime import datetime
from typing import Any, Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.data.models import HourlyLoad
from app.data.repositories._upsert import batch_upsert


class LoadRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    #batch writing without duplicates based on timestamp
    def upsert_many(self, rows: list[dict[str, Any]], batch_size: int = 2000) -> int:
        return batch_upsert(
            db=self.db,
            model=HourlyLoad,
            rows=rows,
            conflict_cols=["timestamp"],
            update_cols=["load_mean", "load_max", "load_std", "source_file"],
            batch_size=batch_size,
        )

    #hourly data consumption ordered
    def get_range(self, start: datetime, end: datetime) -> list[HourlyLoad]:
        stmt = (
            select(HourlyLoad)
            .where(HourlyLoad.timestamp >= start, HourlyLoad.timestamp <= end)
            .order_by(HourlyLoad.timestamp.asc())
        )
        return list(self.db.scalars(stmt).all())


    def get_all(self) -> list[HourlyLoad]:
        stmt = select(HourlyLoad).order_by(HourlyLoad.timestamp.asc())
        return list(self.db.scalars(stmt).all())

    def get_latest_timestamp(self) -> Optional[datetime]:
        stmt = select(func.max(HourlyLoad.timestamp))
        return self.db.scalar(stmt)

    def count(self) -> int:
        stmt = select(func.count(HourlyLoad.id))
        return int(self.db.scalar(stmt) or 0)