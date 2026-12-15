from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories.shipment_repo import ShipmentRepository
from app.schemas.shipment import (
    MilestoneCreate,
    MilestoneResponse,
    ShipmentCreate,
    ShipmentResponse,
    ShipmentUpdate,
)
from app.services.shipment_service import ShipmentService

router = APIRouter(prefix="/shipments", tags=["Shipments"])


def get_shipment_service(db: Session = Depends(get_db)) -> ShipmentService:
    return ShipmentService(ShipmentRepository(db))


@router.get("/", response_model=list[ShipmentResponse])
def list_shipments(
    skip: int = 0,
    limit: int = 50,
    service: ShipmentService = Depends(get_shipment_service),
):
    return service.list_shipments(skip=skip, limit=limit)


@router.post("/", response_model=ShipmentResponse, status_code=status.HTTP_201_CREATED)
def create_shipment(
    payload: ShipmentCreate,
    service: ShipmentService = Depends(get_shipment_service),
):
    return service.create_shipment(payload)


@router.get("/{shipment_id}", response_model=ShipmentResponse)
def get_shipment(
    shipment_id: int,
    service: ShipmentService = Depends(get_shipment_service),
):
    return service.get_shipment(shipment_id)


@router.patch("/{shipment_id}", response_model=ShipmentResponse)
def update_shipment(
    shipment_id: int,
    payload: ShipmentUpdate,
    service: ShipmentService = Depends(get_shipment_service),
):
    return service.update_shipment(shipment_id, payload)


@router.delete("/{shipment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_shipment(
    shipment_id: int,
    service: ShipmentService = Depends(get_shipment_service),
):
    service.delete_shipment(shipment_id)


@router.post(
    "/{shipment_id}/milestones",
    response_model=MilestoneResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_milestone(
    shipment_id: int,
    payload: MilestoneCreate,
    service: ShipmentService = Depends(get_shipment_service),
):
    return service.add_milestone(shipment_id, payload)
