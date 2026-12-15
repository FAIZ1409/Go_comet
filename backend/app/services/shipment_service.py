from fastapi import HTTPException, status

from app.models.shipment import Milestone, Shipment
from app.repositories.shipment_repo import ShipmentRepository
from app.schemas.shipment import MilestoneCreate, ShipmentCreate, ShipmentUpdate


class ShipmentService:
    """Business logic layer for shipment management."""

    def __init__(self, repo: ShipmentRepository) -> None:
        self.repo = repo

    def list_shipments(self, skip: int = 0, limit: int = 50) -> list[Shipment]:
        return self.repo.get_all(skip=skip, limit=limit)

    def get_shipment(self, shipment_id: int) -> Shipment:
        shipment = self.repo.get_by_id(shipment_id)
        if not shipment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Shipment {shipment_id} not found",
            )
        return shipment

    def create_shipment(self, payload: ShipmentCreate) -> Shipment:
        if self.repo.get_by_tracking(payload.tracking_number):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Tracking number {payload.tracking_number} already exists",
            )
        return self.repo.create(payload)

    def update_shipment(self, shipment_id: int, payload: ShipmentUpdate) -> Shipment:
        shipment = self.get_shipment(shipment_id)
        return self.repo.update(shipment, payload)

    def delete_shipment(self, shipment_id: int) -> None:
        shipment = self.get_shipment(shipment_id)
        self.repo.delete(shipment)

    def add_milestone(self, shipment_id: int, payload: MilestoneCreate) -> Milestone:
        self.get_shipment(shipment_id)
        return self.repo.add_milestone(shipment_id, payload)
