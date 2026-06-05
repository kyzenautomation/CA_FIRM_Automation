"""
Client repository — all queries scoped by tenant_id.

Critical: every method takes tenant_id and filters by it. There is no
'cross-tenant' query available here — that's a defense-in-depth design choice.
"""

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from modules.client_manager.models import Client


class ClientRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def add(self, client: Client) -> Client:
        self.db.add(client)
        self.db.flush()
        return client

    def get_by_id(self, tenant_id: str, client_id: str) -> Client | None:
        stmt = select(Client).where(
            Client.tenant_id == tenant_id,
            Client.id == client_id,
            Client.deleted_at.is_(None),
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_phone(self, tenant_id: str, phone: str) -> Client | None:
        stmt = select(Client).where(
            Client.tenant_id == tenant_id,
            Client.phone == phone,
            Client.deleted_at.is_(None),
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_pan(self, tenant_id: str, pan: str) -> Client | None:
        stmt = select(Client).where(
            Client.tenant_id == tenant_id,
            Client.pan == pan,
            Client.deleted_at.is_(None),
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def list_for_tenant(
        self,
        tenant_id: str,
        *,
        search: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[Client], int]:
        base_filters = [Client.tenant_id == tenant_id, Client.deleted_at.is_(None)]

        if search:
            pattern = f"%{search.lower()}%"
            base_filters.append(
                or_(
                    func.lower(Client.name).like(pattern),
                    Client.phone.like(pattern),
                    func.lower(Client.email).like(pattern),
                    func.lower(Client.pan).like(pattern),
                )
            )

        count_stmt = select(func.count()).select_from(Client).where(*base_filters)
        total = self.db.execute(count_stmt).scalar_one()

        stmt = (
            select(Client)
            .where(*base_filters)
            .order_by(Client.name.asc())
            .limit(limit)
            .offset(offset)
        )
        items = list(self.db.execute(stmt).scalars().all())
        return items, total

    def update(self, client: Client) -> Client:
        self.db.flush()
        return client

    def delete(self, client: Client) -> None:
        client.soft_delete()
        self.db.flush()

    def existing_phones(self, tenant_id: str, phones: list[str]) -> set[str]:
        """Return the subset of `phones` already present for this tenant (active rows only)."""
        if not phones:
            return set()
        stmt = select(Client.phone).where(
            Client.tenant_id == tenant_id,
            Client.phone.in_(phones),
            Client.deleted_at.is_(None),
        )
        return set(self.db.execute(stmt).scalars().all())

    def existing_pans(self, tenant_id: str, pans: list[str]) -> set[str]:
        """Return the subset of `pans` already present for this tenant (active rows only)."""
        if not pans:
            return set()
        stmt = select(Client.pan).where(
            Client.tenant_id == tenant_id,
            Client.pan.in_(pans),
            Client.deleted_at.is_(None),
        )
        return set(self.db.execute(stmt).scalars().all())

    def bulk_add(self, clients: list[Client]) -> list[Client]:
        if not clients:
            return clients
        self.db.add_all(clients)
        self.db.flush()
        return clients
