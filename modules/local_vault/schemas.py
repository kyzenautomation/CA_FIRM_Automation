"""Pydantic schemas for the local_vault API."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from modules.local_vault.models import DocumentCategory


class DocumentUpdate(BaseModel):
    category: DocumentCategory | None = None
    fiscal_year: str | None = Field(None, max_length=20)
    period: str | None = Field(None, max_length=50)
    notes: str | None = Field(None, max_length=2000)


class DocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    tenant_id: str
    client_id: str
    original_filename: str
    stored_filename: str
    relative_path: str
    category: str
    fiscal_year: str | None
    period: str | None
    size_bytes: int
    content_type: str | None
    sha256: str | None
    notes: str | None
    uploaded_by: str | None
    created_at: datetime
    updated_at: datetime


class DocumentListResponse(BaseModel):
    items: list[DocumentRead]
    total: int
    limit: int
    offset: int


class VaultStats(BaseModel):
    """Top-level stats for the vault root — used by the Docs UI page."""

    total_documents: int
    total_size_bytes: int
    by_category: dict[str, int]
    vault_root: str
