"""Provider interface and shared dataclasses.

Every provider returns the same shape so the service layer is provider-agnostic.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Protocol


@dataclass
class ProviderResult:
    """Outcome of an outbound send call."""

    success: bool
    provider_message_id: str | None
    raw_response: dict[str, Any] = field(default_factory=dict)
    error_message: str | None = None


@dataclass
class InboundMessage:
    """An incoming user message parsed from a webhook payload."""

    wa_message_id: str
    from_phone: str           # E.164 without leading +
    to_phone_number_id: str   # the WABA phone_number_id that received it
    message_type: str
    body: str | None = None
    media_id: str | None = None
    media_mime_type: str | None = None
    timestamp: datetime | None = None
    raw: dict[str, Any] = field(default_factory=dict)


@dataclass
class StatusUpdate:
    """A delivery / read / failed receipt for a previously-sent outbound message."""

    wa_message_id: str
    status: str               # one of: sent, delivered, read, failed
    timestamp: datetime | None = None
    error_message: str | None = None
    raw: dict[str, Any] = field(default_factory=dict)


# Polymorphic — a parsed webhook produces a list of either of these.
InboundEvent = InboundMessage | StatusUpdate


class WhatsAppProvider(Protocol):
    """Interface every provider implements.

    Providers only know how to talk to their backend. Persistence,
    tenant lookup, and business rules live in the service layer.
    """

    name: str

    def send_text(
        self,
        *,
        to_phone: str,
        body: str,
        access_token: str | None = None,
        phone_number_id: str | None = None,
    ) -> ProviderResult: ...

    def send_template(
        self,
        *,
        to_phone: str,
        template_name: str,
        language: str,
        variables: list[str],
        access_token: str | None = None,
        phone_number_id: str | None = None,
    ) -> ProviderResult: ...

    def verify_webhook(self, *, mode: str, token: str, expected_token: str) -> bool: ...

    def parse_webhook(self, payload: dict[str, Any]) -> list[InboundEvent]: ...
