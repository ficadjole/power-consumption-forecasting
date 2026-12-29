from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.api.schemas import (
    ForecastGenerateRequest,
    ForecastGenerateResponse,
    ForecastItemResponse,
)
from app.data.db import get_Db
from app.services import ForecastService

router = APIRouter(prefix="/api/forecasts", tags=["Forecasts"])


@router.post("/generate", response_model=ForecastGenerateResponse)
def generate_forecast(
    payload: ForecastGenerateRequest,
    db: Session = Depends(get_Db),
):
    try:
        service = ForecastService(db)
        return service.generate_forecast(
            start=payload.start,
            hours=payload.hours,
            model_run_id=payload.model_run_id,
            use_best_model=payload.use_best_model,
            spike_threshold=payload.spike_threshold,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("", response_model=list[ForecastItemResponse])
def get_latest_forecasts(
    start: datetime = Query(...),
    end: datetime = Query(...),
    db: Session = Depends(get_Db),
):
    if end < start:
        raise HTTPException(status_code=400, detail="Parametar 'end' ne može biti pre 'start'.")
    return ForecastService(db).get_latest_forecasts(start=start, end=end)


@router.get("/export")
def export_forecasts_csv(
    start: datetime = Query(...),
    end: datetime = Query(...),
    filename: str = Query(default="forecasts_export.csv"),
    db: Session = Depends(get_Db),
):
    if end < start:
        raise HTTPException(status_code=400, detail="Parametar 'end' ne može biti pre 'start'.")

    csv_content = ForecastService(db).export_forecasts_csv(start=start, end=end)
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )