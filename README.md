# NoComet Supply Chain & Shipment Visibility Platform

A production-grade, full-stack logistics and shipment visibility platform built with **FastAPI**, **React (TypeScript)**, **PostgreSQL**, **Neo4j**, **Celery + Redis**, and **Docker**.

## Architecture & Design Principles

- **Clean / Layered Architecture**: Strict separation of concerns across `api/routers` (HTTP), `services` (business logic), `repositories` (data access), `models` (ORM), and `schemas` (Pydantic validation).
- **SOLID Principles**: Dependency injection via FastAPI `Depends`, single-responsibility services, and interface-driven repository patterns.
- **Polyglot Persistence**:
  - **PostgreSQL**: Relational source of truth for shipments, milestones, and async job records.
  - **Neo4j**: Graph database modeling ports, hubs, and shipping lanes for route discovery and shortest-path queries.
- **Asynchronous Processing**: **Celery** workers backed by **Redis** for background ETA recalculation, shipment simulation, and report generation.

## Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Backend** | Python 3.11, FastAPI, SQLAlchemy, Pydantic v2 |
| **Frontend** | React 18, TypeScript, Vite, Tailwind CSS |
| **Relational DB** | PostgreSQL 16 |
| **Graph DB** | Neo4j 5 |
| **Task Queue** | Celery 5 + Redis 7 |
| **DevOps** | Docker, Docker Compose, GitHub Actions CI |

## Quick Start

### Using Docker Compose (Recommended)

```bash
docker compose up --build
```

- **Frontend**: http://localhost:5173
- **Backend API Docs (Swagger)**: http://localhost:8000/docs
- **Neo4j Browser**: http://localhost:7474

### Local Development

#### Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

#### Celery Worker
```bash
cd backend
celery -A app.worker.celery_app worker --loglevel=info
```

#### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Running Tests

```bash
cd backend
pytest
```
