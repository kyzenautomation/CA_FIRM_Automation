"""Mock provider — never makes a network call.

Used in tests and as the safe local default. Sent messages are appended
to `MockProvider.outbox` so tests can assert on them. Inbound webhook
parsing accepts a simplified test payload format AND the real Meta shape.
"""

import uuid
from datetime import datetime, timezone
from typing import Any

from modules.whatsapp_engine.providers.base import (
    InboundEvent,
    InboundMessage,
    ProviderResult,
    StatusUpdate,
)
from modules.whatsapp_engine.providers.meta import MetaCloudProvider


class MockProvider:
    """Drop-in WhatsApp provider for tests and offline dev."""

    name = "mock"

    def __init__(self) -> None:
        self.outbox: list[dict[str, Any]] = []

    def _record(self, payload: dict[str, Any]) -> str:
        wamid = f"wamid.MOCK_{uuid.uuid4().hex[:16]}"
        self.outbox.append({**payload, "wa_message_id": wamid})
        return wamid

    def send_text(
        self,
        *,
        to_phone: str,
        body: str,
        access_token: str | None = None,
        phone_number_id: str | None = None,
    ) -> ProviderResult:
        wamid = self._record({"type": "text", "to": to_phone, "body": body})
        return ProviderResult(success=True, provider_message_id=wamid, raw_response={"mock": True})

    def send_template(
        self,
        *,
        to_phone: str,
        template_name: str,
        language: str,
        variables: list[str],
        access_token: str | None = None,
        phone_number_id: str | None = None,
    ) -> ProviderResult:
        wamid = self._record(
            {
                "type": "template",
                "to": to_phone,
                "template": template_name,
                "language": language,
                "variables": variables,
            }
        )
        return ProviderResult(success=True, provider_message_id=wamid, raw_response={"mock": True})

    def verify_webhook(self, *, mode: str, token: str, expected_token: str) -> bool:
        return mode == "subscribe" and token == expected_token

    def parse_webhook(self, payload: dict[str, Any]) -> list[InboundEvent]:
        # If payload looks like a real Meta payload, delegate to the meta parser
        # so tests can exercise the real parsing path.
        if "entry" in payload:
            return MetaCloudProvider().parse_webhook(payload)

        # Simplified test payload: {"inbound": [...], "statuses": [...]}
        events: list[InboundEvent] = []
        for m in payload.get("inbound", []):
            events.append(
                InboundMessage(
                    wa_message_id=m.get("wa_message_id", f"wamid.MOCK_IN_{uuid.uuid4().hex[:8]}"),
                    from_phone=str(m["from_phone"]).lstrip("+"),
                    to_phone_number_id=str(m["to_phone_number_id"]),
                    message_type=m.get("type", "text"),
                    body=m.get("body"),
                    timestamp=datetime.now(timezone.utc),
                    raw=m,
                )
            )
        for s in payload.get("statuses", []):
            events.append(
                StatusUpdate(
                    wa_message_id=s["wa_message_id"],
                    status=s["status"],
                    timestamp=datetime.now(timezone.utc),
                    error_message=s.get("error_message"),
                    raw=s,
                )
            )
        return events
