"""ORM models for the deadline engine — templates and per-client deadline instances."""

from datetime import date, datetime
from enum import Enum

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from core.base_models import (
    SoftDeleteMixin,
    TenantScopedMixin,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
)
from core.database import Base


class DeadlineCategory(str, Enum):
    GST = "gst"
    ITR = "itr"
    TDS = "tds"
    ROC = "roc"
    MCA = "mca"
    PF = "pf"
    ESI = "esi"
    OTHER = "other"


class DeadlineFrequency(str, Enum):
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    HALF_YEARLY = "half_yearly"
    ANNUAL = "annual"
    ONCE = "once"


class DeadlineStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    WAIVED = "waived"


class DeadlineTemplate(
    UUIDPrimaryKeyMixin,
    TenantScopedMixin,
    TimestampMixin,
    SoftDeleteMixin,
    Base,
):
    """
    Compliance deadline blueprint — describes what the filing is, not when.

    is_system=True rows are pre-seeded from Indian tax law; is_system=False are custom.
    """

    __tablename__ = "deadline_templates"

    title: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    category: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    frequency: Mapped[str] = mapped_column(String(20), nullable=False)
    # Empty list means applicable to all entity types
    applicable_entity_types: Mapped[list[str]] = mapped_column(
        JSON, nullable=False, default=list
    )
    is_system: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    def __repr__(self) -> str:
        return f"<DeadlineTemplate id={self.id} title={self.title!r}>"


class ClientDeadline(
    UUIDPrimaryKeyMixin,
    TenantScopedMixin,
    TimestampMixin,
    SoftDeleteMixin,
    Base,
):
    """A specific compliance deadline assigned to one client with a concrete due_date."""

    __tablename__ = "client_deadlines"

    client_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("clients.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    # nullable — ad-hoc deadlines don't need a template
    template_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("deadline_templates.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    title: Mapped[str] = mapped_column(String(200), nullable=False)
    category: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    due_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default=DeadlineStatus.PENDING.value,
        index=True,
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    reminder_sent_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    notes: Mapped[str | None] = mapped_column(String(2000), nullable=True)

    def __repr__(self) -> str:
        return f"<ClientDeadline id={self.id} client={self.client_id} due={self.due_date}>"
