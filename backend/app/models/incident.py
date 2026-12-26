"""SQLAlchemy model for incidents."""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, Sequence, String, Uuid, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base

# PostgreSQL sequence for readable incident references
incident_ref_sequence = Sequence(
    "incident_ref_sequence",
    start=1,
    increment=1,
    metadata=Base.metadata,
)


class Incident(Base):
    """Incident record persisted to the database."""

    __tablename__ = "incidents"

    # Unique database identifier
    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    # Human-readable incident reference (e.g. INC-000001)
    incident_ref: Mapped[str] = mapped_column(
        String(20),
        unique=True,
        nullable=False,
        server_default=text(
            "'INC-' || lpad(nextval('incident_ref_sequence')::text, 6, '0')"
        ),
    )

    title: Mapped[str] = mapped_column(String(255), nullable=False)

    source: Mapped[str | None] = mapped_column(String(50))
    resource_type: Mapped[str | None] = mapped_column(String(50))
    resource_name: Mapped[str | None] = mapped_column(String(255))
    namespace: Mapped[str | None] = mapped_column(String(100))

    status: Mapped[str] = mapped_column(
        String(40),
        default="DETECTED",
        server_default="DETECTED",
        nullable=False,
    )

    severity: Mapped[str] = mapped_column(
        String(20),
        default="UNKNOWN",
        server_default="UNKNOWN",
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
