"""Business logic for the deadline engine."""

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from core.exceptions import NotFoundError, ValidationError
from core.logging import get_logger
from modules.client_manager.repository import ClientRepository
from modules.deadline_engine.defaults import (
    DEFAULT_TEMPLATES,
    TEMPLATE_RULES,
    expand_rule,
    parse_fiscal_year,
)
from modules.deadline_engine.models import (
    ClientDeadline,
    DeadlineStatus,
    DeadlineTemplate,
)
from modules.deadline_engine.repository import ClientDeadlineRepository, DeadlineTemplateRepository
from modules.deadline_engine.schemas import (
    ClientDeadlineCreate,
    ClientDeadlineUpdate,
    DeadlineTemplateCreate,
    DeadlineTemplateUpdate,
)
from modules.tenants.repository import TenantRepository

logger = get_logger(__name__)


class DeadlineTemplateService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = DeadlineTemplateRepository(db)
        self.tenant_repo = TenantRepository(db)

    def create(self, tenant_id: str, payload: DeadlineTemplateCreate) -> DeadlineTemplate:
        if not self.tenant_repo.get_by_id(tenant_id):
            raise NotFoundError(f"Tenant '{tenant_id}' not found")

        template = DeadlineTemplate(
            tenant_id=tenant_id,
            title=payload.title,
            description=payload.description,
            category=payload.category.value,
            frequency=payload.frequency.value,
            applicable_entity_types=payload.applicable_entity_types,
            is_system=False,
        )
        template = self.repo.add(template)
        self.db.commit()
        logger.info("template_created", tenant_id=tenant_id, template_id=template.id)
        return template

    def get(self, tenant_id: str, template_id: str) -> DeadlineTemplate:
        template = self.repo.get_by_id(tenant_id, template_id)
        if not template:
            raise NotFoundError(f"DeadlineTemplate '{template_id}' not found")
        return template

    def list_templates(
        self,
        tenant_id: str,
        *,
        category: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[DeadlineTemplate], int]:
        return self.repo.list_for_tenant(
            tenant_id, category=category, limit=limit, offset=offset
        )

    def update(
        self, tenant_id: str, template_id: str, payload: DeadlineTemplateUpdate
    ) -> DeadlineTemplate:
        template = self.get(tenant_id, template_id)
        updates = payload.model_dump(exclude_unset=True)
        for key, value in updates.items():
            if hasattr(value, "value"):
                value = value.value
            setattr(template, key, value)
        self.repo.update(template)
        self.db.commit()
        logger.info("template_updated", template_id=template.id, fields=list(updates.keys()))
        return template

    def delete(self, tenant_id: str, template_id: str) -> None:
        template = self.get(tenant_id, template_id)
        self.repo.delete(template)
        self.db.commit()
        logger.info("template_deleted", tenant_id=tenant_id, template_id=template_id)

    def seed_defaults(self, tenant_id: str) -> int:
        """
        Seed DEFAULT_TEMPLATES for this tenant. Additive idempotent — re-runs add
        only templates whose title doesn't already exist, so growing DEFAULT_TEMPLATES
        between releases reaches tenants on the next click.

        Returns the number of templates newly created (0 if everything already existed).
        """
        if not self.tenant_repo.get_by_id(tenant_id):
            raise NotFoundError(f"Tenant '{tenant_id}' not found")

        existing, _ = self.repo.list_for_tenant(tenant_id, limit=10_000)
        existing_titles = {t.title for t in existing}

        created = 0
        for tmpl in DEFAULT_TEMPLATES:
            if tmpl["title"] in existing_titles:
                continue
            self.db.add(
                DeadlineTemplate(
                    tenant_id=tenant_id,
                    title=tmpl["title"],
                    description=tmpl["description"],
                    category=tmpl["category"].value,
                    frequency=tmpl["frequency"].value,
                    applicable_entity_types=tmpl["applicable_entity_types"],
                    is_system=True,
                )
            )
            created += 1

        if created:
            self.db.commit()
            logger.info("defaults_seeded", tenant_id=tenant_id, count=created)
        else:
            logger.info("defaults_already_seeded", tenant_id=tenant_id)
        return created


class ClientDeadlineService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = ClientDeadlineRepository(db)
        self.client_repo = ClientRepository(db)
        self.tenant_repo = TenantRepository(db)

    def create(self, tenant_id: str, payload: ClientDeadlineCreate) -> ClientDeadline:
        if not self.tenant_repo.get_by_id(tenant_id):
            raise NotFoundError(f"Tenant '{tenant_id}' not found")
        if not self.client_repo.get_by_id(tenant_id, payload.client_id):
            raise NotFoundError(f"Client '{payload.client_id}' not found")

        deadline = ClientDeadline(
            tenant_id=tenant_id,
            client_id=payload.client_id,
            template_id=payload.template_id,
            title=payload.title,
            category=payload.category.value,
            due_date=payload.due_date,
            status=DeadlineStatus.PENDING.value,
            notes=payload.notes,
        )
        deadline = self.repo.add(deadline)
        self.db.commit()
        logger.info("deadline_created", tenant_id=tenant_id, deadline_id=deadline.id)
        return deadline

    def get(self, tenant_id: str, deadline_id: str) -> ClientDeadline:
        deadline = self.repo.get_by_id(tenant_id, deadline_id)
        if not deadline:
            raise NotFoundError(f"ClientDeadline '{deadline_id}' not found")
        return deadline

    def list_deadlines(
        self,
        tenant_id: str,
        *,
        client_id: str | None = None,
        status: str | None = None,
        category: str | None = None,
        due_before=None,
        due_after=None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[ClientDeadline], int]:
        return self.repo.list_for_tenant(
            tenant_id,
            client_id=client_id,
            status=status,
            category=category,
            due_before=due_before,
            due_after=due_after,
            limit=limit,
            offset=offset,
        )

    def update(
        self, tenant_id: str, deadline_id: str, payload: ClientDeadlineUpdate
    ) -> ClientDeadline:
        deadline = self.get(tenant_id, deadline_id)
        updates = payload.model_dump(exclude_unset=True)
        for key, value in updates.items():
            if hasattr(value, "value"):
                value = value.value
            setattr(deadline, key, value)
        # Auto-stamp completed_at when status is set to completed via PATCH
        if updates.get("status") == DeadlineStatus.COMPLETED.value and not deadline.completed_at:
            deadline.completed_at = datetime.now(timezone.utc)
        self.repo.update(deadline)
        self.db.commit()
        logger.info("deadline_updated", deadline_id=deadline.id, fields=list(updates.keys()))
        return deadline

    def mark_complete(self, tenant_id: str, deadline_id: str) -> ClientDeadline:
        deadline = self.get(tenant_id, deadline_id)
        deadline.status = DeadlineStatus.COMPLETED.value
        deadline.completed_at = datetime.now(timezone.utc)
        self.repo.update(deadline)
        self.db.commit()
        logger.info("deadline_completed", deadline_id=deadline.id)
        return deadline

    def waive(self, tenant_id: str, deadline_id: str) -> ClientDeadline:
        deadline = self.get(tenant_id, deadline_id)
        deadline.status = DeadlineStatus.WAIVED.value
        self.repo.update(deadline)
        self.db.commit()
        logger.info("deadline_waived", deadline_id=deadline.id)
        return deadline

    def delete(self, tenant_id: str, deadline_id: str) -> None:
        deadline = self.get(tenant_id, deadline_id)
        self.repo.delete(deadline)
        self.db.commit()
        logger.info("deadline_deleted", tenant_id=tenant_id, deadline_id=deadline_id)

    def generate_for_fiscal_year(
        self,
        tenant_id: str,
        fiscal_year: str,
        *,
        client_ids: list[str] | None = None,
    ) -> dict:
        """
        Materialise system templates into concrete ClientDeadline rows for an FY.

        For each system template, picks the clients whose entity type matches the
        template's ``applicable_entity_types`` (empty list = matches every client).
        Templates without a registered rule (custom user-created system templates)
        are skipped. Idempotent: skips (client, template, due_date) combinations
        that already exist so re-running is safe.
        """
        if not self.tenant_repo.get_by_id(tenant_id):
            raise NotFoundError(f"Tenant '{tenant_id}' not found")

        try:
            fy_start, _ = parse_fiscal_year(fiscal_year)
        except ValueError as e:
            raise ValidationError(str(e)) from e

        # Pull all system templates for this tenant
        stmt = select(DeadlineTemplate).where(
            DeadlineTemplate.tenant_id == tenant_id,
            DeadlineTemplate.is_system.is_(True),
            DeadlineTemplate.deleted_at.is_(None),
        )
        templates = list(self.db.execute(stmt).scalars().all())
        if not templates:
            return {"created": 0, "skipped": 0, "message": "No system templates seeded — seed defaults first."}

        # Resolve the client set. If caller passed explicit ids, restrict to them.
        clients_q, _total = self.client_repo.list_for_tenant(tenant_id, limit=10_000)
        if client_ids:
            allowed = set(client_ids)
            clients_q = [c for c in clients_q if c.id in allowed]
        if not clients_q:
            return {"created": 0, "skipped": 0, "message": "No clients to generate for."}

        existing = self.repo.existing_template_keys(
            tenant_id, [c.id for c in clients_q]
        )

        created = 0
        skipped = 0
        for tmpl in templates:
            rule = TEMPLATE_RULES.get(tmpl.title)
            if not rule:
                # System template without a known rule (e.g. user-edited title) — skip silently.
                continue

            try:
                occurrences = expand_rule(rule, fy_start)
            except ValueError:
                continue

            entity_filter = set(tmpl.applicable_entity_types or [])
            for client in clients_q:
                if entity_filter and client.client_type not in entity_filter:
                    continue
                for (due_date, period_label) in occurrences:
                    key = (client.id, tmpl.id, due_date)
                    if key in existing:
                        skipped += 1
                        continue
                    title = (
                        f"{tmpl.title} — {period_label}" if period_label else tmpl.title
                    )
                    self.db.add(
                        ClientDeadline(
                            tenant_id=tenant_id,
                            client_id=client.id,
                            template_id=tmpl.id,
                            title=title,
                            category=tmpl.category,
                            due_date=due_date,
                            status=DeadlineStatus.PENDING.value,
                        )
                    )
                    existing.add(key)
                    created += 1

        self.db.commit()
        logger.info(
            "deadlines_generated",
            tenant_id=tenant_id,
            fiscal_year=fiscal_year,
            created=created,
            skipped=skipped,
        )
        msg = f"Generated {created} deadlines for FY {fiscal_year}"
        if skipped:
            msg += f" · skipped {skipped} duplicates"
        return {"created": created, "skipped": skipped, "message": msg}
