"""Pydantic schemas for the whatsapp_engine API."""

import re
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from modules.whatsapp_engine.models import (
    MessageDirection,
    MessageStatus,
    MessageType,
    TemplateCategory,
)

# WhatsApp uses E.164 — strip + and we keep digits only when calling the API.
PHONE_REGEX = re.compile(r"^\+?[0-9]{10,15}$")


def _normalize_phone(v: str) -> str:
    v = v.strip().replace(" ", "").replace("-", "").replace("(", "").replace(")", "")
    if not PHONE_REGEX.match(v):
        raise ValueError("phone must be 10-15 digits, optional leading +")
    return v.lstrip("+")


# ── Accounts ─────────────────────────────────────────────────────────────────


class WhatsAppAccountCreate(BaseModel):
    phone_number_id: str = Field(..., min_length=5, max_length=50)
    display_phone_number: str = Field(..., max_length=20)
    business_account_id: str | None = Field(None, max_length=50)
    access_token: str | None = Field(None, max_length=500)
    verify_token: str | None = Field(None, max_length=200)
    provider: str = Field("meta", pattern="^(mock|meta|evolution)$")

    @field_validator("display_phone_number")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        return _normalize_phone(v)


class WhatsAppAccountUpdate(BaseModel):
    display_phone_number: str | None = Field(None, max_length=20)
    business_account_id: str | None = Field(None, max_length=50)
    access_token: str | None = Field(None, max_length=500)
    verify_token: str | None = Field(None, max_length=200)
    is_active: bool | None = None


class WhatsAppAccountRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    tenant_id: str
    phone_number_id: str
    display_phone_number: str
    business_account_id: str | None
    provider: str
    is_active: bool
    created_at: datetime
    updated_at: datetime


# ── Templates ────────────────────────────────────────────────────────────────


class WhatsAppTemplateCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200, pattern=r"^[a-z0-9_]+$")
    language: str = Field("en", min_length=2, max_length=10)
    category: TemplateCategory = TemplateCategory.UTILITY
    body: str = Field(..., min_length=1, max_length=4000)
    variable_count: int = Field(0, ge=0, le=20)
    is_approved: bool = False


class WhatsAppTemplateUpdate(BaseModel):
    body: str | None = Field(None, min_length=1, max_length=4000)
    category: TemplateCategory | None = None
    variable_count: int | None = Field(None, ge=0, le=20)
    is_approved: bool | None = None


class WhatsAppTemplateRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    tenant_id: str
    name: str
    language: str
    category: str
    body: str
    variable_count: int
    is_approved: bool
    created_at: datetime
    updated_at: datetime


class WhatsAppTemplateListResponse(BaseModel):
    items: list[WhatsAppTemplateRead]
    total: int
    limit: int
    offset: int


# ── Send requests ────────────────────────────────────────────────────────────


class SendTextRequest(BaseModel):
    """Send a free-form text. Either client_id OR to_phone is required.

    Note: Meta only allows free-form text within a 24-hour customer service window.
    Outside that window you must use a template.
    """

    client_id: str | None = None
    to_phone: str | None = Field(None, max_length=25)
    body: str = Field(..., min_length=1, max_length=4096)

    @field_validator("to_phone")
    @classmethod
    def validate_phone(cls, v: str | None) -> str | None:
        return _normalize_phone(v) if v else None


class SendTemplateRequest(BaseModel):
    client_id: str | None = None
    to_phone: str | None = Field(None, max_length=25)
    template_name: str = Field(..., min_length=1, max_length=200)
    language: str = Field("en", min_length=2, max_length=10)
    variables: list[str] = Field(default_factory=list)

    @field_validator("to_phone")
    @classmethod
    def validate_phone(cls, v: str | None) -> str | None:
        return _normalize_phone(v) if v else None


# ── Messages ─────────────────────────────────────────────────────────────────


class WhatsAppMessageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    tenant_id: str
    client_id: str | None
    account_id: str | None
    direction: str
    wa_message_id: str | None
    wa_phone: str
    message_type: str
    content: str | None
    template_name: str | None
    template_language: str | None
    template_variables: list[str] | None
    media_url: str | None
    media_mime_type: str | None
    status: str
    error_message: str | None
    provider: str
    sent_at: datetime | None
    delivered_at: datetime | None
    read_at: datetime | None
    created_at: datetime


class WhatsAppMessageListResponse(BaseModel):
    items: list[WhatsAppMessageRead]
    total: int
    limit: int
    offset: int


# ── Webhook ──────────────────────────────────────────────────────────────────


class WebhookAck(BaseModel):
    """Generic ack for the webhook POST. Meta just needs HTTP 200."""

    received: int = 0
    statuses: int = 0
