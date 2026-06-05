"""Pydantic schemas for the deadline_engine API."""

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field

from modules.deadline_engine.models import DeadlineCategory, DeadlineFrequency, DeadlineStatus


# ── Templates ────────────────────────────────────────────────────────────────

class DeadlineTemplateCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=200)
    description: str | None = Field(None, max_length=1000)
    category: DeadlineCategory
    frequency: DeadlineFrequency
    applicable_entity_types: list[str] = Field(default_factory=list)


class DeadlineTemplateUpdate(BaseModel):
    title: str | None = Field(None, min_length=2, max_length=200)
    description: str | None = Field(None, max_length=1000)
    category: DeadlineCategory | None = None
    frequency: DeadlineFrequency | None = None
    applicable_entity_types: list[str] | None = None


class DeadlineTemplateRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    tenant_id: str
    title: str
    description: str | None
    category: str
    frequency: str
    applicable_entity_types: list[str]
    is_system: bool
    created_at: datetime
    updated_at: datetime


class DeadlineTemplateListResponse(BaseModel):
    items: list[DeadlineTemplateRead]
    total: int
    limit: int
    offset: int


# ── Client Deadlines ─────────────────────────────────────────────────────────

class ClientDeadlineCreate(BaseModel):
    client_id: str
    template_id: str | None = None
    title: str = Field(..., min_length=2, max_length=200)
    category: DeadlineCategory
    due_date: date
    notes: str | None = Field(None, max_length=2000)


class ClientDeadlineUpdate(BaseModel):
    title: str | None = Field(None, min_length=2, max_length=200)
    category: DeadlineCategory | None = None
    due_date: date | None = None
    status: DeadlineStatus | None = None
    notes: str | None = Field(None, max_length=2000)


class ClientDeadlineRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    tenant_id: str
    client_id: str
    template_id: str | None
    title: str
    category: str
    due_date: date
    status: str
    completed_at: datetime | None
    reminder_sent_at: datetime | None
    notes: str | None
    created_at: datetime
    updated_at: datetime


class ClientDeadlineListResponse(BaseModel):
    items: list[ClientDeadlineRead]
    total: int
    limit: int
    offset: int


class DeadlineGenerateRequest(BaseModel):
    fiscal_year: str = Field(..., pattern=r"^\d{4}-\d{2}(\d{2})?$", description="e.g. 2025-26 or 2025-2026")
    client_ids: list[str] | None = Field(
        None,
        description="Restrict generation to these clients. None = every client in the tenant.",
    )


class DeadlineGenerateResponse(BaseModel):
    created: int
    skipped: int
    message: str
