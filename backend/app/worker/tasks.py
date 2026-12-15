import time
from app.core.database import SessionLocal
from app.models.shipment import AsyncJob, Shipment
from app.worker.celery_app import celery_app


def _update_job_record(task_id: str, status: str, result: str | None = None) -> None:
    db = SessionLocal()
    try:
        job = db.query(AsyncJob).filter(AsyncJob.task_id == task_id).first()
        if job:
            job.status = status
            job.result = result
            db.commit()
    finally:
        db.close()


@celery_app.task(bind=True, name="recalculate_eta_task")
def recalculate_eta_task(self, shipment_id: int) -> dict[str, object]:
    """Simulate an async ETA recalculation based on carrier & port congestion."""
    time.sleep(2)
    db = SessionLocal()
    try:
        shipment = db.query(Shipment).filter(Shipment.id == shipment_id).first()
        if not shipment:
            _update_job_record(self.request.id, "FAILURE", f"Shipment {shipment_id} not found")
            return {"error": f"Shipment {shipment_id} not found"}

        new_eta = max(1, shipment.eta_days - 1)
        shipment.eta_days = new_eta
        db.commit()
        msg = f"Recalculated ETA for {shipment.tracking_number}: {new_eta} days"
        _update_job_record(self.request.id, "SUCCESS", msg)
        return {"shipment_id": shipment_id, "new_eta_days": new_eta, "message": msg}
    finally:
        db.close()


@celery_app.task(bind=True, name="generate_visibility_report_task")
def generate_visibility_report_task(self) -> dict[str, object]:
    """Generate a summary report of all shipments in PostgreSQL."""
    time.sleep(2)
    db = SessionLocal()
    try:
        total = db.query(Shipment).count()
        msg = f"Generated visibility report across {total} shipments"
        _update_job_record(self.request.id, "SUCCESS", msg)
        return {"total_shipments": total, "message": msg}
    finally:
        db.close()
