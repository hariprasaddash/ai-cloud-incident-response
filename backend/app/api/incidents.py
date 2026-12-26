"""Incident CRUD routes."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.services.analysis import analyze_incident_evidence
from app.api.deps import get_db
from app.core.database import engine, Base
from app.models.incident import Incident
from app.schemas.incident import IncidentCreate, IncidentResponse

router = APIRouter(prefix="/api/incidents", tags=["incidents"])


@router.post(
    "",
    response_model=IncidentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_incident(
    incident_data: IncidentCreate,
    db: Session = Depends(get_db),
):
    """Create a new incident record."""
    new_incident = Incident(**incident_data.model_dump())
    db.add(new_incident)
    db.commit()
    db.refresh(new_incident)
    return new_incident


@router.get(
    "",
    response_model=list[IncidentResponse],
)
def list_incidents(db: Session = Depends(get_db)):
    """List all incidents, newest first."""
    return (
        db.query(Incident)
        .order_by(Incident.created_at.desc())
        .all()
    )


@router.get(
    "/{incident_id}",
    response_model=IncidentResponse,
)
def get_incident(incident_id: str, db: Session = Depends(get_db)):
    """Get a single incident by its UUID."""
    incident = db.query(Incident).filter(Incident.incident_ref == incident_id).first()
    if not incident:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Incident {incident_id} not found",
        )
    return incident
@router.post("/{incident_ref}/analyze")
def analyze_incident(
    incident_ref: str,
    db: Session = Depends(get_db),
):
    incident = (
        db.query(Incident)
        .filter(Incident.incident_ref == incident_ref)
        .first()
    )

    if not incident:
        raise HTTPException(
            status_code=404,
            detail=f"Incident {incident_ref} not found",
        )

    return analyze_incident_evidence(
        db=db,
        incident_id=incident.id,
    )
