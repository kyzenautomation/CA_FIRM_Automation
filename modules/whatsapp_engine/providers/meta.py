"""Meta WhatsApp Cloud API provider.

Docs: https://developers.facebook.com/docs/whatsapp/cloud-api

Calls graph.facebook.com directly via httpx. Reads access_token / phone_number_id
from per-account overrides if provided, else from the global settings.

Webhook payload reference:
https://developers.facebook.com/docs/whatsapp/cloud-api/webhooks/payload-examples
"""

from datetime import datetime, timezone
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

GRAPH_API_VERSION = "v21.0"
GRAPH_API_BASE = f"https://graph.facebook.com/{GRAPH_API_VERSION}"


class MetaCloudProvider:
    name = "meta"

    def _resolve_credentials(
        self,
        access_token: str | None,
        phone_number_id: str | None,
    ) -> tuple[str, str]:
        token = access_token or settings.meta_access_token
        pnid = phone_number_id or settings.meta_phone_number_id
        if not token or not pnid:
            raise RuntimeError(
                "Meta credentials missing — set META_ACCESS_TOKEN and "
                "META_PHONE_NUMBER_ID in .env or attach them to the WhatsAppAccount"
            )
        return token, pnid

    def _post(self, url: str, token: str, body: dict[str, Any]) -> tuple[bool, dict[str, Any]]:
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }
        try:
            resp = httpx.post(url, headers=headers, json=body, timeout=30.0)
        except httpx.HTTPError as exc:
            logger.error("meta_request_failed", url=url, error=str(exc))
            return False, {"error": str(exc)}

        try:
            data = resp.json()
        except ValueError:
            data = {"error": resp.text}

        if resp.status_code >= 400:
            logger.warning("meta_api_error", status=resp.status_code, body=data)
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
        token, pnid = self._resolve_credentials(access_token, phone_number_id)
        url = f"{GRAPH_API_BASE}/{pnid}/messages"
        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": to_phone.lstrip("+"),
            "type": "text",
            "text": {"preview_url": False, "body": body},
        }

        ok, data = self._post(url, token, payload)
        if not ok:
            return ProviderResult(
                success=False,
                provider_message_id=None,
                raw_response=data,
                error_message=_extract_error(data),
            )

        wamid = _first_message_id(data)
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
        token, pnid = self._resolve_credentials(access_token, phone_number_id)
        url = f"{GRAPH_API_BASE}/{pnid}/messages"

        components: list[dict[str, Any]] = []
        if variables:
            components.append(
                {
                    "type": "body",
                    "parameters": [{"type": "text", "text": v} for v in variables],
                }
            )

        payload: dict[str, Any] = {
            "messaging_product": "whatsapp",
            "to": to_phone.lstrip("+"),
            "type": "template",
            "template": {
                "name": template_name,
                "language": {"code": language},
            },
        }
        if components:
            payload["template"]["components"] = components

        ok, data = self._post(url, token, payload)
        if not ok:
            return ProviderResult(
                success=False,
                provider_message_id=None,
                raw_response=data,
                error_message=_extract_error(data),
            )

        wamid = _first_message_id(data)
        return ProviderResult(success=True, provider_message_id=wamid, raw_response=data)

    def verify_webhook(self, *, mode: str, token: str, expected_token: str) -> bool:
        return mode == "subscribe" and token == expected_token

    def parse_webhook(self, payload: dict[str, Any]) -> list[InboundEvent]:
        """Walk Meta's nested webhook envelope and emit flat InboundEvents."""
        events: list[InboundEvent] = []

        for entry in payload.get("entry", []) or []:
            for change in entry.get("changes", []) or []:
                value = change.get("value") or {}
                metadata = value.get("metadata") or {}
                phone_number_id = metadata.get("phone_number_id", "")

                for msg in value.get("messages", []) or []:
                    events.append(_parse_inbound_message(msg, phone_number_id))

                for st in value.get("statuses", []) or []:
                    events.append(_parse_status(st))

        return events


def _extract_error(data: dict[str, Any]) -> str:
    err = data.get("error")
    if isinstance(err, dict):
        return str(err.get("message") or err)
    return str(err) if err else "unknown error"


def _first_message_id(data: dict[str, Any]) -> str | None:
    msgs = data.get("messages") or []
    if msgs and isinstance(msgs, list):
        return msgs[0].get("id")
    return None


def _parse_inbound_message(msg: dict[str, Any], phone_number_id: str) -> InboundMessage:
    msg_type = msg.get("type", "unknown")
    body: str | None = None
    media_id: str | None = None
    media_mime: str | None = None

    if msg_type == "text":
        body = (msg.get("text") or {}).get("body")
    elif msg_type in {"image", "document", "audio", "video"}:
        media = msg.get(msg_type) or {}
        media_id = media.get("id")
        media_mime = media.get("mime_type")
        body = media.get("caption")
    elif msg_type == "interactive":
        interactive = msg.get("interactive") or {}
        if "button_reply" in interactive:
            body = interactive["button_reply"].get("title")
        elif "list_reply" in interactive:
            body = interactive["list_reply"].get("title")
    elif msg_type == "location":
        loc = msg.get("location") or {}
        body = f"{loc.get('latitude')},{loc.get('longitude')}"

    ts_raw = msg.get("timestamp")
    ts: datetime | None
    try:
        ts = datetime.fromtimestamp(int(ts_raw), tz=timezone.utc) if ts_raw else None
    except (TypeError, ValueError):
        ts = None

    return InboundMessage(
        wa_message_id=msg.get("id", ""),
        from_phone=str(msg.get("from", "")).lstrip("+"),
        to_phone_number_id=phone_number_id,
        message_type=msg_type,
        body=body,
        media_id=media_id,
        media_mime_type=media_mime,
        timestamp=ts,
        raw=msg,
    )


def _parse_status(st: dict[str, Any]) -> StatusUpdate:
    ts_raw = st.get("timestamp")
    try:
        ts = datetime.fromtimestamp(int(ts_raw), tz=timezone.utc) if ts_raw else None
    except (TypeError, ValueError):
        ts = None

    err_msg = None
    errors = st.get("errors") or []
    if errors:
        err_msg = errors[0].get("message") or errors[0].get("title")

    return StatusUpdate(
        wa_message_id=st.get("id", ""),
        status=st.get("status", "unknown"),
        timestamp=ts,
        error_message=err_msg,
        raw=st,
    )
