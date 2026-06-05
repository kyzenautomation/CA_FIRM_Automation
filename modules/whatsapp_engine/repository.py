"""Repositories for the WhatsApp engine.

Three repositories — one per ORM model. All tenant-scoped queries take
tenant_id explicitly. The single cross-tenant lookup (by phone_number_id)
exists for webhook routing and is clearly named.
"""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from modules.whatsapp_engine.models import (
    WhatsAppAccount,
    WhatsAppMessage,
    WhatsAppTemplate,
)


class WhatsAppAccountRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def add(self, account: WhatsAppAccount) -> WhatsAppAccount:
        self.db.add(account)
        self.db.flush()
        return account

    def get_by_id(self, tenant_id: str, account_id: str) -> WhatsAppAccount | None:
        stmt = select(WhatsAppAccount).where(
            WhatsAppAccount.tenant_id == tenant_id,
            WhatsAppAccount.id == account_id,
            WhatsAppAccount.deleted_at.is_(None),
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_phone_number_id(self, phone_number_id: str) -> WhatsAppAccount | None:
        """Cross-tenant lookup. Used by the webhook to route incoming messages."""
        stmt = select(WhatsAppAccount).where(
            WhatsAppAccount.phone_number_id == phone_number_id,
            WhatsAppAccount.deleted_at.is_(None),
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def get_active_for_tenant(self, tenant_id: str) -> WhatsAppAccount | None:
        """Returns the first active account for the tenant — or None."""
        stmt = select(WhatsAppAccount).where(
            WhatsAppAccount.tenant_id == tenant_id,
            WhatsAppAccount.is_active.is_(True),
            WhatsAppAccount.deleted_at.is_(None),
        )
        return self.db.execute(stmt).scalars().first()

    def list_for_tenant(self, tenant_id: str) -> list[WhatsAppAccount]:
        stmt = select(WhatsAppAccount).where(
            WhatsAppAccount.tenant_id == tenant_id,
            WhatsAppAccount.deleted_at.is_(None),
        )
        return list(self.db.execute(stmt).scalars().all())

    def update(self, account: WhatsAppAccount) -> WhatsAppAccount:
        self.db.flush()
        return account

    def delete(self, account: WhatsAppAccount) -> None:
        account.soft_delete()
        self.db.flush()


class WhatsAppTemplateRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def add(self, template: WhatsAppTemplate) -> WhatsAppTemplate:
        self.db.add(template)
        self.db.flush()
        return template

    def get_by_id(self, tenant_id: str, template_id: str) -> WhatsAppTemplate | None:
        stmt = select(WhatsAppTemplate).where(
            WhatsAppTemplate.tenant_id == tenant_id,
            WhatsAppTemplate.id == template_id,
            WhatsAppTemplate.deleted_at.is_(None),
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_name(
        self, tenant_id: str, name: str, language: str
    ) -> WhatsAppTemplate | None:
        stmt = select(WhatsAppTemplate).where(
            WhatsAppTemplate.tenant_id == tenant_id,
            WhatsAppTemplate.name == name,
            WhatsAppTemplate.language == language,
            WhatsAppTemplate.deleted_at.is_(None),
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def list_for_tenant(
        self,
        tenant_id: str,
        *,
        category: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[WhatsAppTemplate], int]:
        filters = [
            WhatsAppTemplate.tenant_id == tenant_id,
            WhatsAppTemplate.deleted_at.is_(None),
        ]
        if category:
            filters.append(WhatsAppTemplate.category == category)

        count_stmt = select(func.count()).select_from(WhatsAppTemplate).where(*filters)
        total = self.db.execute(count_stmt).scalar_one()

        stmt = (
            select(WhatsAppTemplate)
            .where(*filters)
            .order_by(WhatsAppTemplate.name.asc())
            .limit(limit)
            .offset(offset)
        )
        items = list(self.db.execute(stmt).scalars().all())
        return items, total

    def update(self, template: WhatsAppTemplate) -> WhatsAppTemplate:
        self.db.flush()
        return template

    def delete(self, template: WhatsAppTemplate) -> None:
        template.soft_delete()
        self.db.flush()


class WhatsAppMessageRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def add(self, message: WhatsAppMessage) -> WhatsAppMessage:
        self.db.add(message)
        self.db.flush()
        return message

    def get_by_id(self, tenant_id: str, message_id: str) -> WhatsAppMessage | None:
        stmt = select(WhatsAppMessage).where(
            WhatsAppMessage.tenant_id == tenant_id,
            WhatsAppMessage.id == message_id,
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_wa_message_id(self, wa_message_id: str) -> WhatsAppMessage | None:
        """Cross-tenant — used by the webhook to update status of an outbound message."""
        stmt = select(WhatsAppMessage).where(WhatsAppMessage.wa_message_id == wa_message_id)
        return self.db.execute(stmt).scalar_one_or_none()

    def list_for_tenant(
        self,
        tenant_id: str,
        *,
        client_id: str | None = None,
        direction: str | None = None,
        status: str | None = None,
        wa_phone: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[WhatsAppMessage], int]:
        filters = [WhatsAppMessage.tenant_id == tenant_id]
        if client_id:
            filters.append(WhatsAppMessage.client_id == client_id)
        if direction:
            filters.append(WhatsAppMessage.direction == direction)
        if status:
            filters.append(WhatsAppMessage.status == status)
        if wa_phone:
            filters.append(WhatsAppMessage.wa_phone == wa_phone)

        count_stmt = select(func.count()).select_from(WhatsAppMessage).where(*filters)
        total = self.db.execute(count_stmt).scalar_one()

        stmt = (
            select(WhatsAppMessage)
            .where(*filters)
            .order_by(WhatsAppMessage.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        items = list(self.db.execute(stmt).scalars().all())
        return items, total

    def update(self, message: WhatsAppMessage) -> WhatsAppMessage:
        self.db.flush()
        return message
