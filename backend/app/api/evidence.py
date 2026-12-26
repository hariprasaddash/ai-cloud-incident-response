
"""Kubernetes evidence collection and persistence routes."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.collectors.k8s import (
    collect_cluster_evidence,
    collect_online_boutique_evidence,
)
from app.models.incident import Incident
from app.models.evidence import IncidentEvidence
from app.schemas.evidence import EvidenceCreate, EvidenceResponse


router = APIRouter(prefix="/api/cluster", tags=["evidence"])

incident_evidence_router = APIRouter(
    prefix="/api/incidents",
    tags=["incident-evidence"],
)


@router.get("/evidence")
def get_cluster_evidence():
    """Return a complete read-only Kubernetes cluster snapshot."""
    return collect_cluster_evidence()


@router.get("/online-boutique")
def get_online_boutique_evidence():
    """Return read-only evidence for Online Boutique Pods."""
    evidence = collect_online_boutique_evidence()
    return {
        "application": "Online Boutique",
        "namespace": "default",
        "total_pods": len(evidence),
        "pods": evidence,
    }


@incident_evidence_router.post(
    "/{incident_ref}/evidence",
    response_model=EvidenceResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_incident_evidence(
    incident_ref: str,
    evidence_data: EvidenceCreate,
    db: Session = Depends(get_db),
):
    """Validate an incident and persist manually supplied evidence."""

    incident = (
        db.query(Incident)
        .filter(Incident.incident_ref == incident_ref)
        .first()
    )

    if not incident:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Incident {incident_ref} not found",
        )

    new_evidence = IncidentEvidence(
        incident_id=incident.id,
        **evidence_data.model_dump(),
    )

    try:
        db.add(new_evidence)
        db.commit()
        db.refresh(new_evidence)
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save incident evidence",
        )

    return new_evidence

@incident_evidence_router.get(
    "/{incident_ref}/evidence",
    response_model=list[EvidenceResponse],
)
def get_incident_evidence(
    incident_ref: str,
    db: Session = Depends(get_db),
):
    """Retrieve all stored evidence for an incident."""

    incident = (
        db.query(Incident)
        .filter(Incident.incident_ref == incident_ref)
        .first()
    )

    if not incident:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Incident {incident_ref} not found",
        )

    evidence_records = (
        db.query(IncidentEvidence)
        .filter(IncidentEvidence.incident_id == incident.id)
        .order_by(IncidentEvidence.collected_at.desc())
        .all()
    )

    return evidence_records


@incident_evidence_router.post(
    "/{incident_ref}/collect-evidence",
    status_code=status.HTTP_201_CREATED,
)
def collect_and_save_incident_evidence(
    incident_ref: str,
    db: Session = Depends(get_db),
):
    """Collect live Kubernetes evidence and save it for an incident."""

    incident = (
        db.query(Incident)
        .filter(Incident.incident_ref == incident_ref)
        .first()
    )

    if not incident:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Incident {incident_ref} not found",
        )

    # Collect live Kubernetes evidence.
    cluster_data = collect_cluster_evidence()

    evidence_records = []

    # Convert each Kubernetes object into a database record.
    evidence_categories = {
        "pods": "POD",
        "nodes": "NODE",
        "events": "EVENT",
    }

    for category, evidence_type in evidence_categories.items():
        for item in cluster_data.get(category, []):
            evidence_records.append(
                IncidentEvidence(
                    incident_id=incident.id,
                    evidence_type=evidence_type,
                    source="Kubernetes",
                    data=item,
                )
            )

    if not evidence_records:
        return {
            "incident_ref": incident_ref,
            "saved_count": 0,
            "message": "No Kubernetes evidence was available.",
        }

    # Save all collected evidence in one transaction.
    try:
        db.add_all(evidence_records)
        db.commit()

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to persist collected Kubernetes evidence",
        )

    return {
        "incident_ref": incident_ref,
        "saved_count": len(evidence_records),
        "saved_by_type": {
            "pods": len(cluster_data.get("pods", [])),
            "nodes": len(cluster_data.get("nodes", [])),
            "events": len(cluster_data.get("events", [])),
        },
        "evidence_ids": [
            str(record.id) for record in evidence_records
        ],
        "message": "Kubernetes evidence collected and saved successfully.",
    }
