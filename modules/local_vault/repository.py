"""LocalDocument repository — all queries scoped by tenant_id."""

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from modules.local_vault.models import LocalDocument


class LocalDocumentRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def add(self, doc: LocalDocument) -> LocalDocument:
        self.db.add(doc)
        self.db.flush()
        return doc

    def get_by_id(self, tenant_id: str, doc_id: str) -> LocalDocument | None:
        stmt = select(LocalDocument).where(
            LocalDocument.tenant_id == tenant_id,
            LocalDocument.id == doc_id,
            LocalDocument.deleted_at.is_(None),
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_sha256(
        self, tenant_id: str, client_id: str, sha256: str
    ) -> LocalDocument | None:
        stmt = select(LocalDocument).where(
            LocalDocument.tenant_id == tenant_id,
            LocalDocument.client_id == client_id,
            LocalDocument.sha256 == sha256,
            LocalDocument.deleted_at.is_(None),
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def list_for_tenant(
        self,
        tenant_id: str,
        *,
        client_id: str | None = None,
        category: str | None = None,
        fiscal_year: str | None = None,
        search: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[LocalDocument], int]:
        filters = [
            LocalDocument.tenant_id == tenant_id,
            LocalDocument.deleted_at.is_(None),
        ]
        if client_id:
            filters.append(LocalDocument.client_id == client_id)
        if category:
            filters.append(LocalDocument.category == category)
        if fiscal_year:
            filters.append(LocalDocument.fiscal_year == fiscal_year)
        if search:
            pattern = f"%{search.lower()}%"
            filters.append(
                or_(
                    func.lower(LocalDocument.original_filename).like(pattern),
                    func.lower(LocalDocument.notes).like(pattern),
                    func.lower(LocalDocument.period).like(pattern),
                )
            )

        count_stmt = select(func.count()).select_from(LocalDocument).where(*filters)
        total = self.db.execute(count_stmt).scalar_one()

        stmt = (
            select(LocalDocument)
            .where(*filters)
            .order_by(LocalDocument.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        items = list(self.db.execute(stmt).scalars().all())
        return items, total

    def stats(self, tenant_id: str) -> tuple[int, int, dict[str, int]]:
        """Return (total_count, total_size_bytes, count_by_category)."""
        base = select(LocalDocument).where(
            LocalDocument.tenant_id == tenant_id,
            LocalDocument.deleted_at.is_(None),
        ).subquery()

        total_count = self.db.execute(select(func.count()).select_from(base)).scalar_one() or 0
        total_size = self.db.execute(
            select(func.coalesce(func.sum(base.c.size_bytes), 0)).select_from(base)
        ).scalar_one() or 0

        by_cat_rows = self.db.execute(
            select(base.c.category, func.count())
            .select_from(base)
            .group_by(base.c.category)
        ).all()
        by_category = {row[0]: row[1] for row in by_cat_rows}

        return total_count, total_size, by_category

    def update(self, doc: LocalDocument) -> LocalDocument:
        self.db.flush()
        return doc

    def delete(self, doc: LocalDocument) -> None:
        doc.soft_delete()
        self.db.flush()
