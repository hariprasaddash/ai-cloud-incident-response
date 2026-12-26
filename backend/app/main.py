"""FastAPI application entry point."""

from fastapi import FastAPI
from app import models  # noqa: F401
from app.api.deps import get_db  # noqa: F401  (ensures get_db is importable)
from app.api.evidence import ( router as evidence_router, incident_evidence_router,)
from app.api.incidents import router as incidents_router
from app.api.simulation import router as simulation_router
from app.core.database import Base, engine, init_db

# Create tables once all models are loaded
init_db()

app = FastAPI(
    title="AI Cloud Incident Response API",
    description="Backend service for detecting and analyzing cloud incidents",
    version="0.1.0",
)

app.include_router(simulation_router)
app.include_router(incidents_router)
app.include_router(evidence_router)
app.include_router(incident_evidence_router)
