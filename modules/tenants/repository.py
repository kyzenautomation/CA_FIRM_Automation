"""
Repository layer — pure DB queries, no business logic.

Why a separate repository: services stay thin and testable, DB queries
are mockable in unit tests, and SQL doesn't leak into business code.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from modules.tenants.models import Tenant


class TenantRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def add(self, tenant: Tenant) -> Tenant:
        self.db.add(tenant)
        self.db.flush()
        return tenant

    def get_by_id(self, tenant_id: str, *, include_deleted: bool = False) -> Tenant | None:
        stmt = select(Tenant).where(Tenant.id == tenant_id)
        if not include_deleted:
            stmt = stmt.where(Tenant.deleted_at.is_(None))
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_subdomain(self, subdomain: str) -> Tenant | None:
        stmt = select(Tenant).where(
            Tenant.subdomain == subdomain.lower(),
            Tenant.deleted_at.is_(None),
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def list_all(self, *, limit: int = 100, offset: int = 0) -> list[Tenant]:
        stmt = (
            select(Tenant)
            .where(Tenant.deleted_at.is_(None))
            .order_by(Tenant.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(self.db.execute(stmt).scalars().all())

    def update(self, tenant: Tenant) -> Tenant:
        self.db.flush()
        return tenant

    def delete(self, tenant: Tenant) -> None:
        tenant.soft_delete()
        self.db.flush()
