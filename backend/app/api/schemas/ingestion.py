from typing import Optional
from pydantic import BaseModel


class IngestionSummaryResponse(BaseModel):
    source_file: str
    rows_ingested: int
    start: Optional[str] = None
    end: Optional[str] = None