from datetime import datetime
from typing import Any, Literal, Optional
from pydantic import BaseModel, ConfigDict, Field


class TrainRequest(BaseModel):
    model_name: str = Field(default="lstm_weather_lag168_ga", min_length=1, max_length=100)
    # Ako korisnik pošalje hyperparams, TrainingService automatski preskače GA
    hyperparams: Optional[dict[str, Any]] = None
    use_ga: Optional[bool] = None
    val_days: int = Field(default=30, ge=7, le=180)
    test_days: int = Field(default=30, ge=7, le=180)
    ga_population_size: int = Field(default=6, ge=2, le=30)
    ga_generations: int = Field(default=4, ge=1, le=20)


class TrainJobResponse(BaseModel):
    job_id: str
    status: Literal["pending", "running", "completed", "failed"]
    message: str
    model_run_id: Optional[int] = None
    error: Optional[str] = None


class ModelRunResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    model_name: str
    hyperparams_json: str
    mae: Optional[float] = None
    rmse: Optional[float] = None
    mape: Optional[float] = None
    train_start: Optional[datetime] = None
    train_end: Optional[datetime] = None
    created_at: datetime