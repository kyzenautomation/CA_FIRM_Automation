"""Business logic for the WhatsApp engine.

Three services in one module:
- WhatsAppAccountService: register / list the Business numbers a tenant owns.
- WhatsAppTemplateService: CRUD on locally-mirrored Meta templates.
- WhatsAppService: actual messaging — send + webhook intake.
"""

from datetime import datetime, timezone
from typing import Any

from sqlalchemy.orm import Session

from core.exceptions import ConflictError, NotFoundError, ValidationError
from core.logging import get_logger
from modules.client_manager.repository import ClientRepository
from modules.tenants.repository import TenantRepository
from modules.whatsapp_engine.models import (
    MessageDirection,
    MessageStatus,
    MessageType,
    WhatsAppAccount,
    WhatsAppMessage,
    WhatsAppTemplate,
)
from modules.whatsapp_engine.providers import (
    InboundMessage,
    StatusUpdate,
    get_provider,
)
from modules.whatsapp_engine.repository import (
    WhatsAppAccountRepository,
    WhatsAppMessageRepository,
    WhatsAppTemplateRepository,
)
from modules.whatsapp_engine.schemas import (
    SendTemplateRequest,
    SendTextRequest,
    WhatsAppAccountCreate,
    WhatsAppAccountUpdate,
    WhatsAppTemplateCreate,
    WhatsAppTemplateUpdate,
)

logger = get_logger(__name__)


# ── Accounts ─────────────────────────────────────────────────────────────────


class WhatsAppAccountService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = WhatsAppAccountRepository(db)
        self.tenant_repo = TenantRepository(db)

    def create(self, tenant_id: str, payload: WhatsAppAccountCreate) -> WhatsAppAccount:
        if not self.tenant_repo.get_by_id(tenant_id):
            raise NotFoundError(f"Tenant '{tenant_id}' not found")

        if self.repo.get_by_phone_number_id(payload.phone_number_id):
            raise ConflictError(
                f"phone_number_id '{payload.phone_number_id}' already registered"
            )

        account = WhatsAppAccount(
            tenant_id=tenant_id,
            phone_number_id=payload.phone_number_id,
            display_phone_number=payload.display_phone_number,
            business_account_id=payload.business_account_id,
            access_token=payload.access_token,
            verify_token=payload.verify_token,
            provider=payload.provider,
            is_active=True,
        )
        account = self.repo.add(account)
        self.db.commit()
        logger.info(
            "whatsapp_account_created",
            tenant_id=tenant_id,
            account_id=account.id,
            phone=account.display_phone_number,
        )
        return account

    def get(self, tenant_id: str, account_id: str) -> WhatsAppAccount:
        account = self.repo.get_by_id(tenant_id, account_id)
        if not account:
            raise NotFoundError(f"WhatsAppAccount '{account_id}' not found")
        return account

    def list_accounts(self, tenant_id: str) -> list[WhatsAppAccount]:
        return self.repo.list_for_tenant(tenant_id)

    def update(
        self, tenant_id: str, account_id: str, payload: WhatsAppAccountUpdate
    ) -> WhatsAppAccount:
        account = self.get(tenant_id, account_id)
        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(account, key, value)
        self.repo.update(account)
        self.db.commit()
        return account

    def delete(self, tenant_id: str, account_id: str) -> None:
        account = self.get(tenant_id, account_id)
        self.repo.delete(account)
        self.db.commit()


# ── Templates ────────────────────────────────────────────────────────────────


class WhatsAppTemplateService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = WhatsAppTemplateRepository(db)
        self.tenant_repo = TenantRepository(db)

    def create(
        self, tenant_id: str, payload: WhatsAppTemplateCreate
    ) -> WhatsAppTemplate:
        if not self.tenant_repo.get_by_id(tenant_id):
            raise NotFoundError(f"Tenant '{tenant_id}' not found")
        if self.repo.get_by_name(tenant_id, payload.name, payload.language):
            raise ConflictError(
                f"Template '{payload.name}' ({payload.language}) already exists"
            )

        template = WhatsAppTemplate(
            tenant_id=tenant_id,
            name=payload.name,
            language=payload.language,
            category=payload.category.value,
            body=payload.body,
            variable_count=payload.variable_count,
            is_approved=payload.is_approved,
        )
        template = self.repo.add(template)
        self.db.commit()
        logger.info("whatsapp_template_created", tenant_id=tenant_id, name=template.name)
        return template

    def get(self, tenant_id: str, template_id: str) -> WhatsAppTemplate:
        template = self.repo.get_by_id(tenant_id, template_id)
        if not template:
            raise NotFoundError(f"WhatsAppTemplate '{template_id}' not found")
        return template

    def list_templates(
        self,
        tenant_id: str,
        *,
        category: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[WhatsAppTemplate], int]:
        return self.repo.list_for_tenant(
            tenant_id, category=category, limit=limit, offset=offset
        )

    def update(
        self, tenant_id: str, template_id: str, payload: WhatsAppTemplateUpdate
    ) -> WhatsAppTemplate:
        template = self.get(tenant_id, template_id)
        for key, value in payload.model_dump(exclude_unset=True).items():
            if hasattr(value, "value"):
                value = value.value
            setattr(template, key, value)
        self.repo.update(template)
        self.db.commit()
        return template

    def delete(self, tenant_id: str, template_id: str) -> None:
        template = self.get(tenant_id, template_id)
        self.repo.delete(template)
        self.db.commit()


# ── Messaging ────────────────────────────────────────────────────────────────


class WhatsAppService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.msg_repo = WhatsAppMessageRepository(db)
        self.account_repo = WhatsAppAccountRepository(db)
        self.template_repo = WhatsAppTemplateRepository(db)
        self.client_repo = ClientRepository(db)
        self.tenant_repo = TenantRepository(db)
        self.provider = get_provider()

    # -- helpers --

    def _resolve_recipient(
        self, tenant_id: str, client_id: str | None, to_phone: str | None
    ) -> tuple[str, str | None]:
        """Returns (phone_E164_no_plus, client_id_or_None).

        If client_id is given, looks up that client's phone. Otherwise uses to_phone.
        Raises ValidationError if neither is provided.
        """
        if client_id:
            client = self.client_repo.get_by_id(tenant_id, client_id)
            if not client:
                raise NotFoundError(f"Client '{client_id}' not found")
            return client.phone.lstrip("+"), client.id

        if to_phone:
            return to_phone.lstrip("+"), None

        raise ValidationError("Either client_id or to_phone must be provided")

    def _account_for_send(self, tenant_id: str) -> WhatsAppAccount | None:
        """Returns the active account for a tenant (None means use settings fallback)."""
        return self.account_repo.get_active_for_tenant(tenant_id)

    # -- outbound --

    def send_text(self, tenant_id: str, payload: SendTextRequest) -> WhatsAppMessage:
        phone, client_id = self._resolve_recipient(
            tenant_id, payload.client_id, payload.to_phone
        )
        account = self._account_for_send(tenant_id)

        message = WhatsAppMessage(
            tenant_id=tenant_id,
            client_id=client_id,
            account_id=account.id if account else None,
            direction=MessageDirection.OUTBOUND.value,
            wa_phone=phone,
            message_type=MessageType.TEXT.value,
            content=payload.body,
            status=MessageStatus.QUEUED.value,
            provider=self.provider.name,
        )
        self.msg_repo.add(message)
        self.db.flush()

        result = self.provider.send_text(
            to_phone=phone,
            body=payload.body,
            access_token=account.access_token if account else None,
            phone_number_id=account.phone_number_id if account else None,
        )

        message.wa_message_id = result.provider_message_id
        message.raw_payload = result.raw_response or None
        if result.success:
            message.status = MessageStatus.SENT.value
            message.sent_at = datetime.now(timezone.utc)
        else:
            message.status = MessageStatus.FAILED.value
            message.error_message = result.error_message

        self.msg_repo.update(message)
        self.db.commit()

        logger.info(
            "whatsapp_text_sent",
            tenant_id=tenant_id,
            message_id=message.id,
            wa_message_id=message.wa_message_id,
            status=message.status,
        )
        return message

    def send_template(
        self, tenant_id: str, payload: SendTemplateRequest
    ) -> WhatsAppMessage:
        phone, client_id = self._resolve_recipient(
            tenant_id, payload.client_id, payload.to_phone
        )
        account = self._account_for_send(tenant_id)

        # Soft check: warn if template is not registered locally, but don't block —
        # operators may send templates that exist on Meta but were never mirrored here.
        local_tmpl = self.template_repo.get_by_name(
            tenant_id, payload.template_name, payload.language
        )
        if local_tmpl and local_tmpl.variable_count != len(payload.variables):
            raise ValidationError(
                f"Template '{payload.template_name}' expects "
                f"{local_tmpl.variable_count} variables, got {len(payload.variables)}"
            )

        message = WhatsAppMessage(
            tenant_id=tenant_id,
            client_id=client_id,
            account_id=account.id if account else None,
            direction=MessageDirection.OUTBOUND.value,
            wa_phone=phone,
            message_type=MessageType.TEMPLATE.value,
            template_name=payload.template_name,
            template_language=payload.language,
            template_variables=payload.variables,
            status=MessageStatus.QUEUED.value,
            provider=self.provider.name,
        )
        self.msg_repo.add(message)
        self.db.flush()

        result = self.provider.send_template(
            to_phone=phone,
            template_name=payload.template_name,
            language=payload.language,
            variables=payload.variables,
            access_token=account.access_token if account else None,
            phone_number_id=account.phone_number_id if account else None,
        )

        message.wa_message_id = result.provider_message_id
        message.raw_payload = result.raw_response or None
        if result.success:
            message.status = MessageStatus.SENT.value
            message.sent_at = datetime.now(timezone.utc)
        else:
            message.status = MessageStatus.FAILED.value
            message.error_message = result.error_message

        self.msg_repo.update(message)
        self.db.commit()

        logger.info(
            "whatsapp_template_sent",
            tenant_id=tenant_id,
            message_id=message.id,
            template=payload.template_name,
            status=message.status,
        )
        return message

    # -- inbound (webhook) --

    def verify_webhook(
        self, mode: str | None, token: str | None, challenge: str | None
    ) -> str | None:
        """Meta's GET handshake. Returns challenge on match, else None."""
        from core.config import settings

        if not mode or not token:
            return None

        # Try active accounts' verify_tokens first, then fall back to settings.
        # In single-tenant local dev we just check the .env value.
        expected = settings.meta_verify_token
        if self.provider.verify_webhook(
            mode=mode, token=token, expected_token=expected
        ):
            return challenge
        return None

    def handle_webhook(self, payload: dict[str, Any]) -> dict[str, int]:
        """Parse + persist webhook events. Returns counts for the response body."""
        events = self.provider.parse_webhook(payload)
        received = 0
        statuses = 0

        for event in events:
            if isinstance(event, InboundMessage):
                if self._persist_inbound(event):
                    received += 1
            elif isinstance(event, StatusUpdate):
                if self._apply_status(event):
                    statuses += 1

        if received or statuses:
            self.db.commit()
            logger.info(
                "whatsapp_webhook_processed", received=received, statuses=statuses
            )
        return {"received": received, "statuses": statuses}

    def _persist_inbound(self, event: InboundMessage) -> bool:
        """Resolve tenant from phone_number_id, link client by phone, save row.

        Returns True if persisted, False if dropped (unknown phone_number_id).
        """
        account = self.account_repo.get_by_phone_number_id(event.to_phone_number_id)
        if not account:
            logger.warning(
                "whatsapp_inbound_unknown_account",
                phone_number_id=event.to_phone_number_id,
            )
            return False

        client = self.client_repo.get_by_phone(account.tenant_id, event.from_phone)
        if not client:
            # Try with leading + in case clients were stored that way.
            client = self.client_repo.get_by_phone(
                account.tenant_id, "+" + event.from_phone
            )

        message = WhatsAppMessage(
            tenant_id=account.tenant_id,
            client_id=client.id if client else None,
            account_id=account.id,
            direction=MessageDirection.INBOUND.value,
            wa_message_id=event.wa_message_id,
            wa_phone=event.from_phone,
            message_type=event.message_type,
            content=event.body,
            media_mime_type=event.media_mime_type,
            status=MessageStatus.RECEIVED.value,
            provider=self.provider.name,
            raw_payload=event.raw,
        )
        self.msg_repo.add(message)
        return True

    def _apply_status(self, event: StatusUpdate) -> bool:
        """Find the original outbound by wa_message_id and update its lifecycle.

        Returns True if a matching message was updated, False otherwise.
        """
        message = self.msg_repo.get_by_wa_message_id(event.wa_message_id)
        if not message:
            logger.debug(
                "whatsapp_status_unknown_message", wa_message_id=event.wa_message_id
            )
            return False

        status = event.status.lower()
        message.status = status
        ts = event.timestamp or datetime.now(timezone.utc)
        if status == MessageStatus.DELIVERED.value:
            message.delivered_at = ts
        elif status == MessageStatus.READ.value:
            message.read_at = ts
        elif status == MessageStatus.FAILED.value:
            message.error_message = event.error_message
        self.msg_repo.update(message)
        return True

    # -- queries --

    def get_message(self, tenant_id: str, message_id: str) -> WhatsAppMessage:
        msg = self.msg_repo.get_by_id(tenant_id, message_id)
        if not msg:
            raise NotFoundError(f"WhatsAppMessage '{message_id}' not found")
        return msg

    def list_messages(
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
        return self.msg_repo.list_for_tenant(
            tenant_id,
            client_id=client_id,
            direction=direction,
            status=status,
            wa_phone=wa_phone,
            limit=limit,
            offset=offset,
        )
