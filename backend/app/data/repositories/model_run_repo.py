import json
from datetime import datetime
from typing import Any, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.data.models import ModelRun


class ModelRunRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    #writing configuration for model
    def create(
        self,
        model_name: str,
        hyperparams: dict[str, Any],
        feature_cols: list[str],
        model_path: str,
        scaler_x_path: str,
        scaler_y_path: str,
        mae: Optional[float] = None,
        rmse: Optional[float] = None,
        mape: Optional[float] = None,
        train_start: Optional[datetime] = None,
        train_end: Optional[datetime] = None,
    ) -> ModelRun:
        run = ModelRun(
            model_name=model_name,
            hyperparams_json=json.dumps(hyperparams),
            feature_cols_json=json.dumps(feature_cols),
            model_path=model_path,
            scaler_x_path=scaler_x_path,
            scaler_y_path=scaler_y_path,
            mae=mae,
            rmse=rmse,
            mape=mape,
            train_start=train_start,
            train_end=train_end,
        )
        self.db.add(run)
        self.db.commit()
        self.db.refresh(run)
        return run

    def get_by_id(self, run_id: int) -> Optional[ModelRun]:
        return self.db.get(ModelRun, run_id)

    #read latest succefully trained model
    def get_latest(self) -> Optional[ModelRun]:
        stmt = select(ModelRun).order_by(ModelRun.created_at.desc(), ModelRun.id.desc()).limit(1)
        return self.db.scalar(stmt)

    #read best model based on mape
    def get_best_by_mape(self) -> Optional[ModelRun]:
        stmt = (
            select(ModelRun)
            .where(ModelRun.mape.is_not(None))
            .order_by(ModelRun.mape.asc())
            .limit(1)
        )
        return self.db.scalar(stmt)

    def list_all(self) -> list[ModelRun]:
        stmt = select(ModelRun).order_by(ModelRun.created_at.desc(), ModelRun.id.desc())
        return list(self.db.scalars(stmt).all())

    def delete(self, run_id: int) -> bool:
        run = self.db.get(ModelRun, run_id)
        if run is None:
            return False
        self.db.delete(run)
        self.db.commit()
        return True