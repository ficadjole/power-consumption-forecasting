from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import DateTime, Float, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.data.db import Base

if TYPE_CHECKING:
    from app.data.models.forecast import Forecast


class ModelRun(Base):
    __tablename__ = "model_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    model_name: Mapped[str] = mapped_column(String(100), nullable=False)
    hyperparams_json: Mapped[str] = mapped_column(Text, nullable=False)
    feature_cols_json: Mapped[str] = mapped_column(Text, nullable=False)
    model_path: Mapped[str] = mapped_column(String(255), nullable=False)
    scaler_x_path: Mapped[str] = mapped_column(String(255), nullable=False)
    scaler_y_path: Mapped[str] = mapped_column(String(255), nullable=False)
    mae: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    rmse: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    mape: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    train_start: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    train_end: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    forecasts: Mapped[list["Forecast"]] = relationship(
        "Forecast",
        back_populates="model_run",
        cascade="all, delete-orphan",
    )