from threading import Lock
from uuid import uuid4

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.schemas import ModelRunResponse, TrainJobResponse, TrainRequest
from app.data.db import SessionLocal, get_Db
from app.data.repositories import ModelRunRepository
from app.services import TrainingService

router = APIRouter(prefix="/api", tags=["Training & Models"])

#Thread-safe status registar of active training in memory
_jobs: dict[str, dict] = {}
_jobs_lock = Lock()


def _run_training_job(job_id: str, payload: TrainRequest) -> None:
    with _jobs_lock:
        _jobs[job_id]["status"] = "running"
        _jobs[job_id]["message"] = "Trening modela je u toku..."

    db = SessionLocal()
    try:
        service = TrainingService(db)
        run = service.train(
            model_name=payload.model_name,
            hyperparams=payload.hyperparams,
            use_ga=payload.use_ga,
            val_days=payload.val_days,
            test_days=payload.test_days,
            ga_population_size=payload.ga_population_size,
            ga_generations=payload.ga_generations,
        )
        with _jobs_lock:
            _jobs[job_id].update({
                "status": "completed",
                "message": "Trening uspešno izvršen",
                "model_run_id": run.id,
            })
    except Exception as exc:
        with _jobs_lock:
            _jobs[job_id].update({
                "status": "failed",
                "message": "Trening nije uspeo",
                "error": str(exc),
            })
    finally:
        db.close()


@router.post("/train", response_model=TrainJobResponse, status_code=status.HTTP_202_ACCEPTED)
def start_training(
    payload: TrainRequest,
    background_tasks: BackgroundTasks,
):
    job_id = str(uuid4())
    with _jobs_lock:
        _jobs[job_id] = {
            "job_id": job_id,
            "status": "pending",
            "message": "Trening je stavljen u red za izvršavanje...",
            "model_run_id": None,
            "error": None,
        }

    background_tasks.add_task(_run_training_job, job_id, payload)
    return _jobs[job_id]


@router.get("/train/status/{job_id}", response_model=TrainJobResponse)
def get_training_status(job_id: str):
    with _jobs_lock:
        job = _jobs.get(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Posao treninga nije pronađen.")
    return job


@router.get("/models", response_model=list[ModelRunResponse])
def list_models(db: Session = Depends(get_Db)):
    return ModelRunRepository(db).list_all()


@router.get("/models/{run_id}", response_model=ModelRunResponse)
def get_model(run_id: int, db: Session = Depends(get_Db)):
    run = ModelRunRepository(db).get_by_id(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Model nije pronađen.")
    return run


@router.delete("/models/{run_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_model(run_id: int, db: Session = Depends(get_Db)):
    deleted = ModelRunRepository(db).delete(run_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Model nije pronađen.")