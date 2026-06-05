"""Pydantic schemas — request/response shapes for the tenants API."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from modules.tenants.models import TenantPlan, TenantStatus


class TenantBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=200)
    contact_email: EmailStr
    contact_phone: str | None = Field(None, max_length=20)


class TenantCreate(TenantBase):
    subdomain: str = Field(..., min_length=3, max_length=63, pattern=r"^[a-z0-9][a-z0-9-]*[a-z0-9]$")
    plan: TenantPlan = TenantPlan.TRIAL

    @field_validator("subdomain")
    @classmethod
    def lowercase_subdomain(cls, v: str) -> str:
        return v.lower()


class TenantUpdate(BaseModel):
    name: str | None = Field(None, min_length=2, max_length=200)
    contact_email: EmailStr | None = None
    contact_phone: str | None = Field(None, max_length=20)
    whatsapp_number: str | None = Field(None, max_length=20)
    plan: TenantPlan | None = None
    status: TenantStatus | None = None
    is_onboarded: bool | None = None


class TenantRead(TenantBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    subdomain: str
    plan: TenantPlan
    status: TenantStatus
    whatsapp_number: str | None
    is_onboarded: bool
    created_at: datetime
    updated_at: datetime
