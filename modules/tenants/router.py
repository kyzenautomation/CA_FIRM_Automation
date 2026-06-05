"""
HTTP routes for tenants.

Tenant CRUD is admin-only — these endpoints don't use the tenant-scoped
dependency since they manage tenants themselves.
"""

from fastapi import APIRouter, status

from core.dependencies import DbSession
from modules.tenants.schemas import TenantCreate, TenantRead, TenantUpdate
from modules.tenants.service import TenantService

router = APIRouter(prefix="/tenants", tags=["tenants"])


@router.post("", response_model=TenantRead, status_code=status.HTTP_201_CREATED)
def create_tenant(payload: TenantCreate, db: DbSession) -> TenantRead:
    tenant = TenantService(db).create(payload)
    return TenantRead.model_validate(tenant)


@router.get("", response_model=list[TenantRead])
def list_tenants(db: DbSession, limit: int = 100, offset: int = 0) -> list[TenantRead]:
    tenants = TenantService(db).list_all(limit=limit, offset=offset)
    return [TenantRead.model_validate(t) for t in tenants]


@router.get("/{tenant_id}", response_model=TenantRead)
def get_tenant(tenant_id: str, db: DbSession) -> TenantRead:
    tenant = TenantService(db).get(tenant_id)
    return TenantRead.model_validate(tenant)


@router.patch("/{tenant_id}", response_model=TenantRead)
def update_tenant(tenant_id: str, payload: TenantUpdate, db: DbSession) -> TenantRead:
    tenant = TenantService(db).update(tenant_id, payload)
    return TenantRead.model_validate(tenant)


@router.delete("/{tenant_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tenant(tenant_id: str, db: DbSession) -> None:
    TenantService(db).delete(tenant_id)
