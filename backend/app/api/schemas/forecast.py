from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class ForecastGenerateRequest(BaseModel):
    start: datetime
    hours: int = Field(default=168, ge=1, le=744)
    model_run_id: Optional[int] = None
    use_best_model: bool = False
    spike_threshold: Optional[float] = None


class ForecastGenerateResponse(BaseModel):
    model_run_id: int
    model_name: str
    start: str
    end: str
    hours_forecasted: int
    spike_count: int


class ForecastItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    model_run_id: int
    target_timestamp: datetime
    predicted_load: float
    actual_load: Optional[float] = None
    is_spike: int
    created_at: datetime