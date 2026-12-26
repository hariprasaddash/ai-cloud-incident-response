"""Pydantic schemas for incident evidence."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class EvidenceCreate(BaseModel):
    """Payload for storing incident evidence."""

    evidence_type: str = Field(min_length=1, max_length=50)
    source: str = Field(min_length=1, max_length=50)
    data: dict[str, Any]


class EvidenceResponse(BaseModel):
    """Shape of evidence returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    incident_id: UUID
    evidence_type: str
    source: str
    data: dict[str, Any]
    collected_at: datetime
