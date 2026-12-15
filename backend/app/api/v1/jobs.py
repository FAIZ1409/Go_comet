from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories.shipment_repo import ShipmentRepository
from app.schemas.shipment import AsyncJobResponse
from app.worker.tasks import generate_visibility_report_task, recalculate_eta_task

router = APIRouter(prefix="/jobs", tags=["Async Jobs (Celery)"])


@router.get("/", response_model=list[AsyncJobResponse])
def list_jobs(limit: int = 20, db: Session = Depends(get_db)):
    return ShipmentRepository(db).get_jobs(limit=limit)


@router.post("/recalculate-eta/{shipment_id}", response_model=AsyncJobResponse, status_code=status.HTTP_202_ACCEPTED)
def trigger_eta_recalculation(shipment_id: int, db: Session = Depends(get_db)):
    repo = ShipmentRepository(db)
    if not repo.get_by_id(shipment_id):
        raise HTTPException(status_code=404, detail=f"Shipment {shipment_id} not found")
    task = recalculate_eta_task.delay(shipment_id)
    return repo.create_job(task_id=task.id, job_type="RECALCULATE_ETA", status="PENDING")


@router.post("/visibility-report", response_model=AsyncJobResponse, status_code=status.HTTP_202_ACCEPTED)
def trigger_visibility_report(db: Session = Depends(get_db)):
    repo = ShipmentRepository(db)
    task = generate_visibility_report_task.delay()
    return repo.create_job(task_id=task.id, job_type="VISIBILITY_REPORT", status="PENDING")
