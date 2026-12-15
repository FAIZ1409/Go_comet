from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

from app.models.shipment import ShipmentStatus


class MilestoneCreate(BaseModel):
    location: str = Field(..., min_length=2, max_length=100)
    description: str = Field(..., min_length=2, max_length=500)


class MilestoneResponse(MilestoneCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    shipment_id: int
    recorded_at: datetime


class ShipmentCreate(BaseModel):
    tracking_number: str = Field(..., min_length=3, max_length=64, examples=["GC-2026-001"])
    origin_port: str = Field(..., min_length=2, max_length=100, examples=["INNSA"])
    destination_port: str = Field(..., min_length=2, max_length=100, examples=["NLRTM"])
    carrier: str = Field(..., min_length=2, max_length=100, examples=["Maersk"])
    eta_days: int = Field(default=14, ge=1, le=180)


class ShipmentUpdate(BaseModel):
    status: ShipmentStatus | None = None
    eta_days: int | None = Field(default=None, ge=0, le=180)
    carrier: str | None = Field(default=None, min_length=2, max_length=100)


class ShipmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    tracking_number: str
    origin_port: str
    destination_port: str
    carrier: str
    status: ShipmentStatus
    eta_days: int
    created_at: datetime
    updated_at: datetime
    milestones: list[MilestoneResponse] = []


class AsyncJobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    task_id: str
    job_type: str
    status: str
    result: str | None = None
    created_at: datetime
