"""
Deadline Engine repositories — all queries scoped by tenant_id.

get_upcoming() is intentionally cross-tenant: it runs inside the scheduler
(a privileged internal process), not in the request path.
"""

from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from modules.deadline_engine.models import ClientDeadline, DeadlineStatus, DeadlineTemplate


class DeadlineTemplateRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def add(self, template: DeadlineTemplate) -> DeadlineTemplate:
        self.db.add(template)
        self.db.flush()
        return template

    def get_by_id(self, tenant_id: str, template_id: str) -> DeadlineTemplate | None:
        stmt = select(DeadlineTemplate).where(
            DeadlineTemplate.tenant_id == tenant_id,
            DeadlineTemplate.id == template_id,
            DeadlineTemplate.deleted_at.is_(None),
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def get_system_template_count(self, tenant_id: str) -> int:
        stmt = (
            select(func.count())
            .select_from(DeadlineTemplate)
            .where(
                DeadlineTemplate.tenant_id == tenant_id,
                DeadlineTemplate.is_system.is_(True),
                DeadlineTemplate.deleted_at.is_(None),
            )
        )
        return self.db.execute(stmt).scalar_one()

    def list_for_tenant(
        self,
        tenant_id: str,
        *,
        category: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[DeadlineTemplate], int]:
        filters = [
            DeadlineTemplate.tenant_id == tenant_id,
            DeadlineTemplate.deleted_at.is_(None),
        ]
        if category:
            filters.append(DeadlineTemplate.category == category)

        count_stmt = select(func.count()).select_from(DeadlineTemplate).where(*filters)
        total = self.db.execute(count_stmt).scalar_one()

        stmt = (
            select(DeadlineTemplate)
            .where(*filters)
            .order_by(DeadlineTemplate.category.asc(), DeadlineTemplate.title.asc())
            .limit(limit)
            .offset(offset)
        )
        items = list(self.db.execute(stmt).scalars().all())
        return items, total

    def update(self, template: DeadlineTemplate) -> DeadlineTemplate:
        self.db.flush()
        return template

    def delete(self, template: DeadlineTemplate) -> None:
        template.soft_delete()
        self.db.flush()


class ClientDeadlineRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def add(self, deadline: ClientDeadline) -> ClientDeadline:
        self.db.add(deadline)
        self.db.flush()
        return deadline

    def get_by_id(self, tenant_id: str, deadline_id: str) -> ClientDeadline | None:
        stmt = select(ClientDeadline).where(
            ClientDeadline.tenant_id == tenant_id,
            ClientDeadline.id == deadline_id,
            ClientDeadline.deleted_at.is_(None),
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def list_for_tenant(
        self,
        tenant_id: str,
        *,
        client_id: str | None = None,
        status: str | None = None,
        category: str | None = None,
        due_before: date | None = None,
        due_after: date | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[ClientDeadline], int]:
        filters = [
            ClientDeadline.tenant_id == tenant_id,
            ClientDeadline.deleted_at.is_(None),
        ]
        if client_id:
            filters.append(ClientDeadline.client_id == client_id)
        if status:
            filters.append(ClientDeadline.status == status)
        if category:
            filters.append(ClientDeadline.category == category)
        if due_before:
            filters.append(ClientDeadline.due_date <= due_before)
        if due_after:
            filters.append(ClientDeadline.due_date >= due_after)

        count_stmt = select(func.count()).select_from(ClientDeadline).where(*filters)
        total = self.db.execute(count_stmt).scalar_one()

        stmt = (
            select(ClientDeadline)
            .where(*filters)
            .order_by(ClientDeadline.due_date.asc())
            .limit(limit)
            .offset(offset)
        )
        items = list(self.db.execute(stmt).scalars().all())
        return items, total

    def existing_template_keys(
        self, tenant_id: str, client_ids: list[str]
    ) -> set[tuple[str, str, date]]:
        """
        Returns the set of (client_id, template_id, due_date) keys already present
        for the given clients — used by the generator to skip duplicates.
        Soft-deleted rows are included so we don't recreate them.
        """
        if not client_ids:
            return set()
        stmt = select(
            ClientDeadline.client_id,
            ClientDeadline.template_id,
            ClientDeadline.due_date,
        ).where(
            ClientDeadline.tenant_id == tenant_id,
            ClientDeadline.client_id.in_(client_ids),
            ClientDeadline.template_id.is_not(None),
        )
        return {(c, t, d) for c, t, d in self.db.execute(stmt).all()}

    def get_upcoming(self, *, due_before: date) -> list[ClientDeadline]:
        """Cross-tenant: returns all PENDING deadlines due on or before due_before."""
        stmt = (
            select(ClientDeadline)
            .where(
                ClientDeadline.deleted_at.is_(None),
                ClientDeadline.status == DeadlineStatus.PENDING.value,
                ClientDeadline.due_date <= due_before,
            )
            .order_by(ClientDeadline.due_date.asc())
        )
        return list(self.db.execute(stmt).scalars().all())

    def update(self, deadline: ClientDeadline) -> ClientDeadline:
        self.db.flush()
        return deadline

    def delete(self, deadline: ClientDeadline) -> None:
        deadline.soft_delete()
        self.db.flush()
