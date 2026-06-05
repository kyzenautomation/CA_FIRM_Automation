"""ORM models for the WhatsApp engine.

Three tables:
- WhatsAppAccount: maps a tenant to its WhatsApp Business phone_number_id.
  The webhook uses the incoming phone_number_id to find the right tenant.
- WhatsAppTemplate: tenant's registered Meta-approved message templates.
- WhatsAppMessage: append-only log of every inbound and outbound message.
"""

from datetime import datetime
from enum import Enum

from sqlalchemy import Boolean, DateTime, ForeignKey, JSON, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from core.base_models import (
    SoftDeleteMixin,
    TenantScopedMixin,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
)
from core.database import Base


class MessageDirection(str, Enum):
    INBOUND = "inbound"
    OUTBOUND = "outbound"


class MessageType(str, Enum):
    TEXT = "text"
    TEMPLATE = "template"
    IMAGE = "image"
    DOCUMENT = "document"
    AUDIO = "audio"
    VIDEO = "video"
    LOCATION = "location"
    CONTACTS = "contacts"
    INTERACTIVE = "interactive"
    UNKNOWN = "unknown"


class MessageStatus(str, Enum):
    # outbound lifecycle
    QUEUED = "queued"
    SENT = "sent"
    DELIVERED = "delivered"
    READ = "read"
    FAILED = "failed"
    # inbound only
    RECEIVED = "received"


class TemplateCategory(str, Enum):
    UTILITY = "utility"
    MARKETING = "marketing"
    AUTHENTICATION = "authentication"


class WhatsAppAccount(
    UUIDPrimaryKeyMixin,
    TenantScopedMixin,
    TimestampMixin,
    SoftDeleteMixin,
    Base,
):
    """A WhatsApp Business number connected to a tenant.

    phone_number_id is unique across all tenants — that's how webhooks route
    incoming messages to the right tenant.
    """

    __tablename__ = "whatsapp_accounts"
    __table_args__ = (
        UniqueConstraint("phone_number_id", name="uq_whatsapp_accounts_phone_number_id"),
    )

    # Meta WhatsApp Business identifiers
    phone_number_id: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    display_phone_number: Mapped[str] = mapped_column(String(20), nullable=False)
    business_account_id: Mapped[str | None] = mapped_column(String(50), nullable=True)

    # Optional per-account overrides (else falls back to settings)
    access_token: Mapped[str | None] = mapped_column(String(500), nullable=True)
    verify_token: Mapped[str | None] = mapped_column(String(200), nullable=True)
    provider: Mapped[str] = mapped_column(String(20), nullable=False, default="meta")

    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    def __repr__(self) -> str:
        return f"<WhatsAppAccount id={self.id} number={self.display_phone_number}>"


class WhatsAppTemplate(
    UUIDPrimaryKeyMixin,
    TenantScopedMixin,
    TimestampMixin,
    SoftDeleteMixin,
    Base,
):
    """A Meta-approved message template registered locally.

    Meta requires templates to be pre-approved server-side. This row is the
    local mirror — name + language must match what Meta has approved.
    """

    __tablename__ = "whatsapp_templates"
    __table_args__ = (
        UniqueConstraint(
            "tenant_id", "name", "language",
            name="uq_whatsapp_templates_tenant_name_lang",
        ),
    )

    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    language: Mapped[str] = mapped_column(String(10), nullable=False, default="en")
    category: Mapped[str] = mapped_column(
        String(20), nullable=False, default=TemplateCategory.UTILITY.value
    )
    body: Mapped[str] = mapped_column(String(4000), nullable=False)
    variable_count: Mapped[int] = mapped_column(default=0, nullable=False)
    is_approved: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    def __repr__(self) -> str:
        return f"<WhatsAppTemplate id={self.id} name={self.name!r} lang={self.language}>"


class WhatsAppMessage(
    UUIDPrimaryKeyMixin,
    TenantScopedMixin,
    TimestampMixin,
    Base,
):
    """One WhatsApp message — inbound or outbound. No soft delete; this is an audit log."""

    __tablename__ = "whatsapp_messages"

    client_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("clients.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    account_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("whatsapp_accounts.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    direction: Mapped[str] = mapped_column(String(10), nullable=False, index=True)
    wa_message_id: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    wa_phone: Mapped[str] = mapped_column(String(25), nullable=False, index=True)

    message_type: Mapped[str] = mapped_column(String(20), nullable=False)
    content: Mapped[str | None] = mapped_column(String(8000), nullable=True)

    template_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    template_language: Mapped[str | None] = mapped_column(String(10), nullable=True)
    template_variables: Mapped[list[str] | None] = mapped_column(JSON, nullable=True)

    media_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    media_mime_type: Mapped[str | None] = mapped_column(String(100), nullable=True)

    status: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    error_message: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    provider: Mapped[str] = mapped_column(String(20), nullable=False, default="mock")

    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    delivered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    read_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    raw_payload: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    def __repr__(self) -> str:
        return (
            f"<WhatsAppMessage id={self.id} direction={self.direction} "
            f"phone={self.wa_phone} status={self.status}>"
        )
