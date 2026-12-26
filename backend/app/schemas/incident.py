"""Pydantic schemas for incident requests and responses."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class IncidentCreate(BaseModel):
    """Payload for creating a new incident."""

    title: str = Field(min_length=1, max_length=255)

    source: str | None = Field(default=None, max_length=50)
    resource_type: str | None = Field(default=None, max_length=50)
    resource_name: str | None = Field(default=None, max_length=255)
    namespace: str | None = Field(default=None, max_length=100)

    severity: str = "UNKNOWN"


class IncidentResponse(BaseModel):
    """Shape of an incident returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    incident_ref: str
    title: str
    source: str | None
    resource_type: str | None
    resource_name: str | None
    namespace: str | None
    status: str
    severity: str
    created_at: datetime
    updated_at: datetime
