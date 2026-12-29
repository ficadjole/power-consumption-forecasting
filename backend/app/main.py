from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routers import forecast,training,ingestion
from app.data.db import init_Db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_Db()
    yield


app = FastAPI(
    title="Power Load Forecasting API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ingestion.router)
app.include_router(training.router)
app.include_router(forecast.router)


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok"}