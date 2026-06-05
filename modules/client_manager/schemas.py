"""Pydantic schemas for the client_manager API."""

import re
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from modules.client_manager.models import ClientType

PAN_REGEX = re.compile(r"^[A-Z]{5}[0-9]{4}[A-Z]$")
GSTIN_REGEX = re.compile(r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z]$")
PHONE_REGEX = re.compile(r"^\+?[0-9]{10,15}$")


class ClientBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=200)
    phone: str = Field(..., max_length=20)
    email: EmailStr | None = None
    pan: str | None = Field(None, max_length=10)
    gstin: str | None = Field(None, max_length=15)
    client_type: ClientType = ClientType.INDIVIDUAL
    services: list[str] = Field(default_factory=list)
    address: str | None = Field(None, max_length=500)
    city: str | None = Field(None, max_length=100)
    state: str | None = Field(None, max_length=100)
    pincode: str | None = Field(None, max_length=10)
    notes: str | None = Field(None, max_length=2000)

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        v = v.strip().replace(" ", "").replace("-", "")
        if not PHONE_REGEX.match(v):
            raise ValueError("phone must be 10-15 digits, optional leading +")
        return v

    @field_validator("pan")
    @classmethod
    def validate_pan(cls, v: str | None) -> str | None:
        if v is None:
            return v
        v = v.strip().upper()
        if not PAN_REGEX.match(v):
            raise ValueError("PAN must match format AAAAA9999A")
        return v

    @field_validator("gstin")
    @classmethod
    def validate_gstin(cls, v: str | None) -> str | None:
        if v is None:
            return v
        v = v.strip().upper()
        if not GSTIN_REGEX.match(v):
            raise ValueError("Invalid GSTIN format")
        return v


class ClientCreate(ClientBase):
    pass


class ClientUpdate(BaseModel):
    name: str | None = Field(None, min_length=2, max_length=200)
    phone: str | None = Field(None, max_length=20)
    email: EmailStr | None = None
    pan: str | None = Field(None, max_length=10)
    gstin: str | None = Field(None, max_length=15)
    client_type: ClientType | None = None
    services: list[str] | None = None
    address: str | None = Field(None, max_length=500)
    city: str | None = Field(None, max_length=100)
    state: str | None = Field(None, max_length=100)
    pincode: str | None = Field(None, max_length=10)
    notes: str | None = Field(None, max_length=2000)


class ClientRead(ClientBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    tenant_id: str
    created_at: datetime
    updated_at: datetime


class ClientListResponse(BaseModel):
    items: list[ClientRead]
    total: int
    limit: int
    offset: int


class ImportRowError(BaseModel):
    row: int
    field: str | None = None
    message: str


class ClientImportResult(BaseModel):
    total_rows: int
    created: int
    skipped: int
    errors: list[ImportRowError] = Field(default_factory=list)
