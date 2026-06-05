"""HTTP routes for the WhatsApp engine.

Two route groups:
- /whatsapp/...  — tenant-scoped: send, list messages, manage templates/accounts.
- /whatsapp/webhook — public: Meta calls these. Tenant is resolved from payload.
"""

from typing import Any

from fastapi import APIRouter, Body, Query, Request
from fastapi import status as http_status
from fastapi.responses import PlainTextResponse

from core.dependencies import CurrentTenantId, DbSession
from modules.whatsapp_engine.models import MessageDirection, MessageStatus, TemplateCategory
from modules.whatsapp_engine.schemas import (
    SendTemplateRequest,
    SendTextRequest,
    WebhookAck,
    WhatsAppAccountCreate,
    WhatsAppAccountRead,
    WhatsAppAccountUpdate,
    WhatsAppMessageListResponse,
    WhatsAppMessageRead,
    WhatsAppTemplateCreate,
    WhatsAppTemplateListResponse,
    WhatsAppTemplateRead,
    WhatsAppTemplateUpdate,
)
from modules.whatsapp_engine.service import (
    WhatsAppAccountService,
    WhatsAppService,
    WhatsAppTemplateService,
)

router = APIRouter(tags=["whatsapp_engine"])

_messages = APIRouter(prefix="/whatsapp")
_accounts = APIRouter(prefix="/whatsapp/accounts")
_templates = APIRouter(prefix="/whatsapp/templates")
_webhook = APIRouter(prefix="/whatsapp/webhook")


# ── Send + history ───────────────────────────────────────────────────────────


@_messages.post(
    "/send",
    response_model=WhatsAppMessageRead,
    status_code=http_status.HTTP_201_CREATED,
    summary="Send a free-form text message (within 24-hour window only)",
)
def send_text(
    payload: SendTextRequest,
    db: DbSession,
    tenant_id: CurrentTenantId,
) -> WhatsAppMessageRead:
    msg = WhatsAppService(db).send_text(tenant_id, payload)
    return WhatsAppMessageRead.model_validate(msg)


@_messages.post(
    "/send-template",
    response_model=WhatsAppMessageRead,
    status_code=http_status.HTTP_201_CREATED,
    summary="Send a Meta-approved template message",
)
def send_template(
    payload: SendTemplateRequest,
    db: DbSession,
    tenant_id: CurrentTenantId,
) -> WhatsAppMessageRead:
    msg = WhatsAppService(db).send_template(tenant_id, payload)
    return WhatsAppMessageRead.model_validate(msg)


@_messages.get("/messages", response_model=WhatsAppMessageListResponse)
def list_messages(
    db: DbSession,
    tenant_id: CurrentTenantId,
    client_id: str | None = Query(None),
    direction: MessageDirection | None = Query(None),
    msg_status: MessageStatus | None = Query(None, alias="status"),
    wa_phone: str | None = Query(None),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
) -> WhatsAppMessageListResponse:
    items, total = WhatsAppService(db).list_messages(
        tenant_id,
        client_id=client_id,
        direction=direction.value if direction else None,
        status=msg_status.value if msg_status else None,
        wa_phone=wa_phone,
        limit=limit,
        offset=offset,
    )
    return WhatsAppMessageListResponse(
        items=[WhatsAppMessageRead.model_validate(m) for m in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@_messages.get("/messages/{message_id}", response_model=WhatsAppMessageRead)
def get_message(
    message_id: str, db: DbSession, tenant_id: CurrentTenantId
) -> WhatsAppMessageRead:
    msg = WhatsAppService(db).get_message(tenant_id, message_id)
    return WhatsAppMessageRead.model_validate(msg)


# ── Accounts ─────────────────────────────────────────────────────────────────


@_accounts.post("", response_model=WhatsAppAccountRead, status_code=http_status.HTTP_201_CREATED)
def create_account(
    payload: WhatsAppAccountCreate,
    db: DbSession,
    tenant_id: CurrentTenantId,
) -> WhatsAppAccountRead:
    account = WhatsAppAccountService(db).create(tenant_id, payload)
    return WhatsAppAccountRead.model_validate(account)


@_accounts.get("", response_model=list[WhatsAppAccountRead])
def list_accounts(db: DbSession, tenant_id: CurrentTenantId) -> list[WhatsAppAccountRead]:
    items = WhatsAppAccountService(db).list_accounts(tenant_id)
    return [WhatsAppAccountRead.model_validate(a) for a in items]


@_accounts.get("/{account_id}", response_model=WhatsAppAccountRead)
def get_account(
    account_id: str, db: DbSession, tenant_id: CurrentTenantId
) -> WhatsAppAccountRead:
    account = WhatsAppAccountService(db).get(tenant_id, account_id)
    return WhatsAppAccountRead.model_validate(account)


@_accounts.patch("/{account_id}", response_model=WhatsAppAccountRead)
def update_account(
    account_id: str,
    payload: WhatsAppAccountUpdate,
    db: DbSession,
    tenant_id: CurrentTenantId,
) -> WhatsAppAccountRead:
    account = WhatsAppAccountService(db).update(tenant_id, account_id, payload)
    return WhatsAppAccountRead.model_validate(account)


@_accounts.delete("/{account_id}", status_code=http_status.HTTP_204_NO_CONTENT)
def delete_account(account_id: str, db: DbSession, tenant_id: CurrentTenantId) -> None:
    WhatsAppAccountService(db).delete(tenant_id, account_id)


# ── Templates ────────────────────────────────────────────────────────────────


@_templates.post(
    "", response_model=WhatsAppTemplateRead, status_code=http_status.HTTP_201_CREATED
)
def create_template(
    payload: WhatsAppTemplateCreate,
    db: DbSession,
    tenant_id: CurrentTenantId,
) -> WhatsAppTemplateRead:
    tmpl = WhatsAppTemplateService(db).create(tenant_id, payload)
    return WhatsAppTemplateRead.model_validate(tmpl)


@_templates.get("", response_model=WhatsAppTemplateListResponse)
def list_templates(
    db: DbSession,
    tenant_id: CurrentTenantId,
    category: TemplateCategory | None = Query(None),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
) -> WhatsAppTemplateListResponse:
    items, total = WhatsAppTemplateService(db).list_templates(
        tenant_id,
        category=category.value if category else None,
        limit=limit,
        offset=offset,
    )
    return WhatsAppTemplateListResponse(
        items=[WhatsAppTemplateRead.model_validate(t) for t in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@_templates.get("/{template_id}", response_model=WhatsAppTemplateRead)
def get_template(
    template_id: str, db: DbSession, tenant_id: CurrentTenantId
) -> WhatsAppTemplateRead:
    tmpl = WhatsAppTemplateService(db).get(tenant_id, template_id)
    return WhatsAppTemplateRead.model_validate(tmpl)


@_templates.patch("/{template_id}", response_model=WhatsAppTemplateRead)
def update_template(
    template_id: str,
    payload: WhatsAppTemplateUpdate,
    db: DbSession,
    tenant_id: CurrentTenantId,
) -> WhatsAppTemplateRead:
    tmpl = WhatsAppTemplateService(db).update(tenant_id, template_id, payload)
    return WhatsAppTemplateRead.model_validate(tmpl)


@_templates.delete("/{template_id}", status_code=http_status.HTTP_204_NO_CONTENT)
def delete_template(
    template_id: str, db: DbSession, tenant_id: CurrentTenantId
) -> None:
    WhatsAppTemplateService(db).delete(tenant_id, template_id)


# ── Webhook (public — no tenant header) ──────────────────────────────────────


@_webhook.get("", include_in_schema=True, summary="Meta verification handshake")
def verify_webhook(
    db: DbSession,
    hub_mode: str | None = Query(None, alias="hub.mode"),
    hub_verify_token: str | None = Query(None, alias="hub.verify_token"),
    hub_challenge: str | None = Query(None, alias="hub.challenge"),
) -> PlainTextResponse:
    challenge = WhatsAppService(db).verify_webhook(
        hub_mode, hub_verify_token, hub_challenge
    )
    if challenge is None:
        return PlainTextResponse("forbidden", status_code=403)
    # Meta expects raw text echo of the challenge
    return PlainTextResponse(challenge, status_code=200)


@_webhook.post("", response_model=WebhookAck, summary="Meta webhook event delivery")
async def receive_webhook(
    request: Request,
    db: DbSession,
    payload: dict[str, Any] = Body(...),
) -> WebhookAck:
    counts = WhatsAppService(db).handle_webhook(payload)
    return WebhookAck(**counts)


router.include_router(_messages)
router.include_router(_accounts)
router.include_router(_templates)
router.include_router(_webhook)
