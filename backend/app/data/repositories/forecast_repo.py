from datetime import datetime
from typing import Any, Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.data.models import Forecast
from app.data.repositories._upsert import batch_upsert


class ForecastRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    #batch writing by model_run_id, target_timestamp if there is already some data it rewrite it
    def upsert_many(self, rows: list[dict[str, Any]], batch_size: int = 2000) -> int:
        now = datetime.utcnow()
        normalized = [{**r, "created_at": r.get("created_at", now)} for r in rows]

        return batch_upsert(
            db=self.db,
            model=Forecast,
            rows=normalized,
            conflict_cols=["model_run_id", "target_timestamp"],
            update_cols=["predicted_load", "actual_load", "is_spike", "created_at"],
            batch_size=batch_size,
        )

    #returns last succefully executed forecast
    def get_latest_by_range(self, start: datetime, end: datetime) -> list[Forecast]:
        rn = (
            func.row_number()
            .over(
                partition_by=Forecast.target_timestamp,
                order_by=(Forecast.created_at.desc(), Forecast.id.desc()),
            )
            .label("rn")
        )
        subq = (
            select(Forecast.id.label("fid"), rn)
            .where(Forecast.target_timestamp >= start, Forecast.target_timestamp <= end)
            .subquery()
        )
        stmt = (
            select(Forecast)
            .join(subq, Forecast.id == subq.c.fid)
            .where(subq.c.rn == 1)
            .order_by(Forecast.target_timestamp.asc())
        )
        return list(self.db.scalars(stmt).all())

    #return foreacst for model, based on its model_run_id
    def get_by_model_run(
        self,
        model_run_id: int,
        start: Optional[datetime] = None,
        end: Optional[datetime] = None,
    ) -> list[Forecast]:
        stmt = select(Forecast).where(Forecast.model_run_id == model_run_id)
        if start is not None:
            stmt = stmt.where(Forecast.target_timestamp >= start)
        if end is not None:
            stmt = stmt.where(Forecast.target_timestamp <= end)
        stmt = stmt.order_by(Forecast.target_timestamp.asc())
        return list(self.db.scalars(stmt).all())