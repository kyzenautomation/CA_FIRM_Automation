"""Evolution API provider — self-hosted unofficial WhatsApp bridge.

Reference: https://doc.evolution-api.com

Evolution exposes a REST API over a WhatsApp Web session. Use it only if you
understand the ToS implications. The Meta Cloud API is the supported path.

This implementation covers the minimum: send_text, send_template (mapped to text
since Evolution does not have native template support), and a simple webhook
parser. Extend as needed.
"""

from typing import Any

import httpx

from core.config import settings
from core.logging import get_logger
from modules.whatsapp_engine.providers.base import (
    InboundEvent,
    InboundMessage,
    ProviderResult,
    StatusUpdate,
)

logger = get_logger(__name__)


class EvolutionProvider:
    name = "evolution"

    def _credentials(self) -> tuple[str, str]:
        url = settings.evolution_api_url.rstrip("/")
        key = settings.evolution_api_key
        if not url or not key:
            raise RuntimeError(
                "Evolution credentials missing — set EVOLUTION_API_URL and "
                "EVOLUTION_API_KEY in .env"
            )
        return url, key

    def _post(self, path: str, body: dict[str, Any]) -> tuple[bool, dict[str, Any]]:
        base, key = self._credentials()
        headers = {"apikey": key, "Content-Type": "application/json"}
        try:
            resp = httpx.post(f"{base}{path}", headers=headers, json=body, timeout=30.0)
        except httpx.HTTPError as exc:
            logger.error("evolution_request_failed", path=path, error=str(exc))
            return False, {"error": str(exc)}

        try:
            data = resp.json()
        except ValueError:
            data = {"error": resp.text}
        if resp.status_code >= 400:
            return False, data
        return True, data

    def send_text(
        self,
        *,
        to_phone: str,
        body: str,
        access_token: str | None = None,
        phone_number_id: str | None = None,
    ) -> ProviderResult:
        # phone_number_id is the Evolution "instance name" in this provider.
        instance = phone_number_id or "default"
        ok, data = self._post(
            f"/message/sendText/{instance}",
            {"number": to_phone.lstrip("+"), "text": body},
        )
        if not ok:
            return ProviderResult(
                success=False,
                provider_message_id=None,
                raw_response=data,
                error_message=str(data.get("error") or data),
            )
        wamid = (data.get("key") or {}).get("id") or data.get("id")
        return ProviderResult(success=True, provider_message_id=wamid, raw_response=data)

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
        # Evolution has no Meta-style template — render a plain text fallback.
        rendered = template_name + (" " + " | ".join(variables) if variables else "")
        return self.send_text(
            to_phone=to_phone,
            body=rendered,
            access_token=access_token,
            phone_number_id=phone_number_id,
        )

    def verify_webhook(self, *, mode: str, token: str, expected_token: str) -> bool:
        # Evolution doesn't use Meta's hub.challenge handshake; just match the token.
        return token == expected_token

    def parse_webhook(self, payload: dict[str, Any]) -> list[InboundEvent]:
        events: list[InboundEvent] = []
        event = payload.get("event")
        data = payload.get("data") or {}

        if event == "messages.upsert":
            key = data.get("key") or {}
            message = data.get("message") or {}
            body = (
                message.get("conversation")
                or (message.get("extendedTextMessage") or {}).get("text")
            )
            from_phone = str(key.get("remoteJid") or "").split("@")[0]
            events.append(
                InboundMessage(
                    wa_message_id=key.get("id", ""),
                    from_phone=from_phone,
                    to_phone_number_id=str(payload.get("instance", "")),
                    message_type="text" if body else "unknown",
                    body=body,
                    raw=payload,
                )
            )
        elif event == "messages.update":
            for upd in payload.get("data", []) if isinstance(data, list) else [data]:
                key = upd.get("key") or {}
                events.append(
                    StatusUpdate(
                        wa_message_id=key.get("id", ""),
                        status=str(upd.get("status", "unknown")).lower(),
                        raw=upd,
                    )
                )

        return events
