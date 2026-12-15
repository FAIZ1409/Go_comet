import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.main import app

SQLALCHEMY_DATABASE_URL = "sqlite://"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


client = TestClient(app)


def test_health_check():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_shipment_crud_and_milestones():
    payload = {
        "tracking_number": "GC-TEST-100",
        "origin_port": "INNSA",
        "destination_port": "NLRTM",
        "carrier": "Maersk",
        "eta_days": 14,
    }
    create_res = client.post("/api/v1/shipments/", json=payload)
    assert create_res.status_code == 201
    shipment = create_res.json()
    assert shipment["tracking_number"] == "GC-TEST-100"

    # Duplicate tracking number should return 409
    dup_res = client.post("/api/v1/shipments/", json=payload)
    assert dup_res.status_code == 409

    # Add milestone
    ms_res = client.post(
        f"/api/v1/shipments/{shipment['id']}/milestones",
        json={"location": "AEJEA", "description": "Vessel berthed at Jebel Ali"},
    )
    assert ms_res.status_code == 201
    assert ms_res.json()["location"] == "AEJEA"

    # Update shipment
    patch_res = client.patch(
        f"/api/v1/shipments/{shipment['id']}",
        json={"status": "IN_TRANSIT", "eta_days": 10},
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["status"] == "IN_TRANSIT"

    # Delete shipment
    del_res = client.delete(f"/api/v1/shipments/{shipment['id']}")
    assert del_res.status_code == 204
