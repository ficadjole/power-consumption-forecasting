from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import DateTime, Float, ForeignKey, Integer, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.data.db import Base

if TYPE_CHECKING:
    from app.data.models.model_run import ModelRun


class Forecast(Base):
    __tablename__ = "forecasts"
    __table_args__ = (
        UniqueConstraint("model_run_id", "target_timestamp", name="uq_model_target_ts"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    model_run_id: Mapped[int] = mapped_column(
        ForeignKey("model_runs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    target_timestamp: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    predicted_load: Mapped[float] = mapped_column(Float, nullable=False)
    actual_load: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    is_spike: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    model_run: Mapped["ModelRun"] = relationship("ModelRun", back_populates="forecasts")