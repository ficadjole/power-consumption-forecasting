from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.api.schemas import IngestionSummaryResponse
from app.data.db import get_Db
from app.services import IngestionService

router = APIRouter(prefix="/api/ingest", tags=["Ingestion"])


@router.post("/load", response_model=IngestionSummaryResponse)
async def upload_load_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_Db),
):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Dozvoljeni su samo CSV fajlovi.")

    content = await file.read()
    try:
        service = IngestionService(db)
        return service.ingest_load_csv(source=content, source_file=file.filename)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/weather", response_model=IngestionSummaryResponse)
async def upload_weather_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_Db),
):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Dozvoljeni su samo CSV fajlovi.")

    content = await file.read()
    try:
        service = IngestionService(db)
        return service.ingest_weather_csv(source=content, source_file=file.filename)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc