from sqlalchemy.orm import Session

from app.models.shipment import AsyncJob, Milestone, Shipment
from app.schemas.shipment import MilestoneCreate, ShipmentCreate, ShipmentUpdate


class ShipmentRepository:
    """Data-access layer for Shipment, Milestone, and AsyncJob entities."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_all(self, skip: int = 0, limit: int = 50) -> list[Shipment]:
        return self.db.query(Shipment).offset(skip).limit(limit).all()

    def get_by_id(self, shipment_id: int) -> Shipment | None:
        return self.db.query(Shipment).filter(Shipment.id == shipment_id).first()

    def get_by_tracking(self, tracking_number: str) -> Shipment | None:
        return self.db.query(Shipment).filter(Shipment.tracking_number == tracking_number).first()

    def create(self, payload: ShipmentCreate) -> Shipment:
        shipment = Shipment(**payload.model_dump())
        self.db.add(shipment)
        self.db.commit()
        self.db.refresh(shipment)
        return shipment

    def update(self, shipment: Shipment, payload: ShipmentUpdate) -> Shipment:
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(shipment, field, value)
        self.db.commit()
        self.db.refresh(shipment)
        return shipment

    def delete(self, shipment: Shipment) -> None:
        self.db.delete(shipment)
        self.db.commit()

    def add_milestone(self, shipment_id: int, payload: MilestoneCreate) -> Milestone:
        milestone = Milestone(shipment_id=shipment_id, **payload.model_dump())
        self.db.add(milestone)
        self.db.commit()
        self.db.refresh(milestone)
        return milestone

    def create_job(self, task_id: str, job_type: str, status: str = "PENDING") -> AsyncJob:
        job = AsyncJob(task_id=task_id, job_type=job_type, status=status)
        self.db.add(job)
        self.db.commit()
        self.db.refresh(job)
        return job

    def get_jobs(self, limit: int = 20) -> list[AsyncJob]:
        return self.db.query(AsyncJob).order_by(AsyncJob.created_at.desc()).limit(limit).all()

    def get_job_by_task_id(self, task_id: str) -> AsyncJob | None:
        return self.db.query(AsyncJob).filter(AsyncJob.task_id == task_id).first()
