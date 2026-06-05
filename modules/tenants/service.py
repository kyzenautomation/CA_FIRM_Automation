"""
Service layer — business logic for tenant operations.

The router calls services. Services call repositories. This separation lets
you reuse logic from CLI scripts, background workers, or other modules.
"""

from sqlalchemy.orm import Session

from core.exceptions import ConflictError, NotFoundError
from core.logging import get_logger
from modules.tenants.models import Tenant
from modules.tenants.repository import TenantRepository
from modules.tenants.schemas import TenantCreate, TenantUpdate

logger = get_logger(__name__)


class TenantService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = TenantRepository(db)

    def create(self, payload: TenantCreate) -> Tenant:
        if self.repo.get_by_subdomain(payload.subdomain):
            raise ConflictError(f"Subdomain '{payload.subdomain}' is already taken")

        tenant = Tenant(
            name=payload.name,
            subdomain=payload.subdomain,
            contact_email=payload.contact_email,
            contact_phone=payload.contact_phone,
            plan=payload.plan.value,
        )
        tenant = self.repo.add(tenant)
        self.db.commit()
        logger.info("tenant_created", tenant_id=tenant.id, subdomain=tenant.subdomain)
        return tenant

    def get(self, tenant_id: str) -> Tenant:
        tenant = self.repo.get_by_id(tenant_id)
        if not tenant:
            raise NotFoundError(f"Tenant '{tenant_id}' not found")
        return tenant

    def get_by_subdomain(self, subdomain: str) -> Tenant:
        tenant = self.repo.get_by_subdomain(subdomain)
        if not tenant:
            raise NotFoundError(f"Tenant with subdomain '{subdomain}' not found")
        return tenant

    def list_all(self, limit: int = 100, offset: int = 0) -> list[Tenant]:
        return self.repo.list_all(limit=limit, offset=offset)

    def update(self, tenant_id: str, payload: TenantUpdate) -> Tenant:
        tenant = self.get(tenant_id)
        updates = payload.model_dump(exclude_unset=True)
        for key, value in updates.items():
            if hasattr(value, "value"):  # enum → string
                value = value.value
            setattr(tenant, key, value)
        tenant = self.repo.update(tenant)
        self.db.commit()
        logger.info("tenant_updated", tenant_id=tenant.id, fields=list(updates.keys()))
        return tenant

    def delete(self, tenant_id: str) -> None:
        tenant = self.get(tenant_id)
        self.repo.delete(tenant)
        self.db.commit()
        logger.info("tenant_deleted", tenant_id=tenant_id)
