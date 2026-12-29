from datetime import datetime
from typing import Optional
from sqlalchemy import DateTime, Float, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column
from app.data.db import Base

class HourlyLoad(Base):
    __tablename__ = "hourly_load"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, unique=True, index=True, nullable=False)
    load_mean: Mapped[float] = mapped_column(Float, nullable=False)
    load_max: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    load_std: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    source_file: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)