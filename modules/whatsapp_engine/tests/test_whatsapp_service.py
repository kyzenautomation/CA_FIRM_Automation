"""Tests for the WhatsApp engine — uses MockProvider, no network."""

import pytest

from core.exceptions import ConflictError, NotFoundError, ValidationError
from modules.client_manager.schemas import ClientCreate
from modules.client_manager.service import ClientService
from modules.tenants.schemas import TenantCreate
from modules.tenants.service import TenantService
from modules.whatsapp_engine.models import (
    MessageDirection,
    MessageStatus,
    MessageType,
    TemplateCategory,
)
from modules.whatsapp_engine.providers.factory import set_provider_override
from modules.whatsapp_engine.providers.mock import MockProvider
from modules.whatsapp_engine.schemas import (
    SendTemplateRequest,
    SendTextRequest,
    WhatsAppAccountCreate,
    WhatsAppTemplateCreate,
)
from modules.whatsapp_engine.service import (
    WhatsAppAccountService,
    WhatsAppService,
    WhatsAppTemplateService,
)


@pytest.fixture
def mock_provider():
    """Force-install a fresh MockProvider for each test, then clear after."""
    provider = MockProvider()
    set_provider_override(provider)
    yield provider
    set_provider_override(None)


@pytest.fixture
def tenant(db_session):
    return TenantService(db_session).create(
        TenantCreate(name="WA CA Firm", subdomain="wafirm", contact_email="t@t.com")
    )


@pytest.fixture
def client(db_session, tenant):
    return ClientService(db_session).create(
        tenant.id, ClientCreate(name="Rakesh Mehta", phone="9876543210")
    )


@pytest.fixture
def account(db_session, tenant):
    return WhatsAppAccountService(db_session).create(
        tenant.id,
        WhatsAppAccountCreate(
            phone_number_id="100200300",
            display_phone_number="918888888888",
            provider="mock",
        ),
    )


# ── Accounts ─────────────────────────────────────────────────────────────────


def test_create_account(db_session, tenant):
    svc = WhatsAppAccountService(db_session)
    acc = svc.create(
        tenant.id,
        WhatsAppAccountCreate(
            phone_number_id="abc123",
            display_phone_number="919876500000",
            provider="meta",
        ),
    )
    assert acc.id
    assert acc.tenant_id == tenant.id
    assert acc.phone_number_id == "abc123"
    assert acc.is_active is True


def test_duplicate_phone_number_id_rejected(db_session, tenant):
    svc = WhatsAppAccountService(db_session)
    svc.create(
        tenant.id,
        WhatsAppAccountCreate(
            phone_number_id="duplicate", display_phone_number="918000000000"
        ),
    )
    with pytest.raises(ConflictError):
        svc.create(
            tenant.id,
            WhatsAppAccountCreate(
                phone_number_id="duplicate", display_phone_number="917000000000"
            ),
        )


# ── Templates ────────────────────────────────────────────────────────────────


def test_create_template(db_session, tenant):
    svc = WhatsAppTemplateService(db_session)
    tmpl = svc.create(
        tenant.id,
        WhatsAppTemplateCreate(
            name="gst_reminder",
            language="en",
            category=TemplateCategory.UTILITY,
            body="Hi {{1}}, your GSTR-3B for {{2}} is due on {{3}}.",
            variable_count=3,
        ),
    )
    assert tmpl.id
    assert tmpl.variable_count == 3


def test_template_name_lowercase_only():
    with pytest.raises(ValueError):
        WhatsAppTemplateCreate(
            name="GST_Reminder",  # uppercase rejected
            body="hi",
        )


def test_template_unique_per_tenant_name_lang(db_session, tenant):
    svc = WhatsAppTemplateService(db_session)
    svc.create(
        tenant.id,
        WhatsAppTemplateCreate(name="welcome", language="en", body="Hello"),
    )
    with pytest.raises(ConflictError):
        svc.create(
            tenant.id,
            WhatsAppTemplateCreate(name="welcome", language="en", body="Hi again"),
        )
    # Same name with different language is allowed
    hindi = svc.create(
        tenant.id,
        WhatsAppTemplateCreate(name="welcome", language="hi", body="नमस्ते"),
    )
    assert hindi.language == "hi"


# ── Send (text) ──────────────────────────────────────────────────────────────


def test_send_text_to_client(db_session, mock_provider, tenant, client, account):
    svc = WhatsAppService(db_session)
    msg = svc.send_text(
        tenant.id,
        SendTextRequest(client_id=client.id, body="Hello Rakesh, your ITR is filed."),
    )
    assert msg.id
    assert msg.direction == MessageDirection.OUTBOUND.value
    assert msg.status == MessageStatus.SENT.value
    assert msg.wa_phone == "9876543210"
    assert msg.client_id == client.id
    assert msg.account_id == account.id
    assert msg.wa_message_id is not None
    # Provider received it
    assert len(mock_provider.outbox) == 1
    assert mock_provider.outbox[0]["body"] == "Hello Rakesh, your ITR is filed."


def test_send_text_to_phone_directly(db_session, mock_provider, tenant, account):
    svc = WhatsAppService(db_session)
    msg = svc.send_text(
        tenant.id,
        SendTextRequest(to_phone="919999999999", body="Ad-hoc"),
    )
    assert msg.client_id is None
    assert msg.wa_phone == "919999999999"
    assert msg.status == MessageStatus.SENT.value


def test_send_text_requires_recipient(db_session, mock_provider, tenant, account):
    with pytest.raises(ValidationError):
        WhatsAppService(db_session).send_text(
            tenant.id, SendTextRequest(body="orphan")
        )


def test_send_text_invalid_client(db_session, mock_provider, tenant, account):
    with pytest.raises(NotFoundError):
        WhatsAppService(db_session).send_text(
            tenant.id, SendTextRequest(client_id="nonexistent", body="hi")
        )


# ── Send (template) ──────────────────────────────────────────────────────────


def test_send_template(db_session, mock_provider, tenant, client, account):
    WhatsAppTemplateService(db_session).create(
        tenant.id,
        WhatsAppTemplateCreate(
            name="gst_reminder",
            language="en",
            body="Hi {{1}}, GSTR-3B due on {{2}}.",
            variable_count=2,
            is_approved=True,
        ),
    )
    svc = WhatsAppService(db_session)
    msg = svc.send_template(
        tenant.id,
        SendTemplateRequest(
            client_id=client.id,
            template_name="gst_reminder",
            language="en",
            variables=["Rakesh", "20-Aug-2025"],
        ),
    )
    assert msg.message_type == MessageType.TEMPLATE.value
    assert msg.template_name == "gst_reminder"
    assert msg.template_variables == ["Rakesh", "20-Aug-2025"]
    assert msg.status == MessageStatus.SENT.value


def test_send_template_variable_count_mismatch(
    db_session, mock_provider, tenant, client, account
):
    WhatsAppTemplateService(db_session).create(
        tenant.id,
        WhatsAppTemplateCreate(
            name="payment_due", body="Hi {{1}}, please pay {{2}}", variable_count=2
        ),
    )
    with pytest.raises(ValidationError):
        WhatsAppService(db_session).send_template(
            tenant.id,
            SendTemplateRequest(
                client_id=client.id,
                template_name="payment_due",
                variables=["Only one"],
            ),
        )


# ── Webhook (inbound) ────────────────────────────────────────────────────────


def test_webhook_inbound_links_to_existing_client(
    db_session, mock_provider, tenant, client, account
):
    payload = {
        "inbound": [
            {
                "wa_message_id": "wamid.IN_001",
                "from_phone": "9876543210",
                "to_phone_number_id": account.phone_number_id,
                "type": "text",
                "body": "Got it, thanks!",
            }
        ]
    }
    counts = WhatsAppService(db_session).handle_webhook(payload)
    assert counts == {"received": 1, "statuses": 0}

    items, total = WhatsAppService(db_session).list_messages(
        tenant.id, direction=MessageDirection.INBOUND.value
    )
    assert total == 1
    assert items[0].client_id == client.id
    assert items[0].content == "Got it, thanks!"
    assert items[0].status == MessageStatus.RECEIVED.value


def test_webhook_inbound_unknown_client_still_persists(
    db_session, mock_provider, tenant, account
):
    payload = {
        "inbound": [
            {
                "wa_message_id": "wamid.IN_002",
                "from_phone": "910000000000",  # not in clients
                "to_phone_number_id": account.phone_number_id,
                "type": "text",
                "body": "Who is this?",
            }
        ]
    }
    WhatsAppService(db_session).handle_webhook(payload)
    items, total = WhatsAppService(db_session).list_messages(
        tenant.id, direction=MessageDirection.INBOUND.value
    )
    assert total == 1
    assert items[0].client_id is None
    assert items[0].wa_phone == "910000000000"


def test_webhook_unknown_phone_number_id_dropped(db_session, mock_provider, tenant):
    """No matching account => message is dropped (logged)."""
    payload = {
        "inbound": [
            {
                "wa_message_id": "wamid.IN_003",
                "from_phone": "919999999999",
                "to_phone_number_id": "unknown_pnid",
                "type": "text",
                "body": "Hello?",
            }
        ]
    }
    counts = WhatsAppService(db_session).handle_webhook(payload)
    assert counts == {"received": 0, "statuses": 0}


# ── Webhook (status updates) ─────────────────────────────────────────────────


def test_webhook_status_updates_outbound_message(
    db_session, mock_provider, tenant, client, account
):
    sent = WhatsAppService(db_session).send_text(
        tenant.id, SendTextRequest(client_id=client.id, body="Reminder")
    )
    payload = {
        "statuses": [
            {"wa_message_id": sent.wa_message_id, "status": "delivered"},
            {"wa_message_id": sent.wa_message_id, "status": "read"},
        ]
    }
    counts = WhatsAppService(db_session).handle_webhook(payload)
    assert counts["statuses"] == 2

    refreshed = WhatsAppService(db_session).get_message(tenant.id, sent.id)
    assert refreshed.status == MessageStatus.READ.value
    assert refreshed.delivered_at is not None
    assert refreshed.read_at is not None


# ── Webhook verification handshake ───────────────────────────────────────────


def test_verify_webhook_accepts_correct_token(db_session, mock_provider, monkeypatch):
    from core import config as config_module
    monkeypatch.setattr(config_module.settings, "meta_verify_token", "expected-token")
    challenge = WhatsAppService(db_session).verify_webhook(
        "subscribe", "expected-token", "challenge-string"
    )
    assert challenge == "challenge-string"


def test_verify_webhook_rejects_wrong_token(db_session, mock_provider, monkeypatch):
    from core import config as config_module
    monkeypatch.setattr(config_module.settings, "meta_verify_token", "expected-token")
    challenge = WhatsAppService(db_session).verify_webhook(
        "subscribe", "wrong-token", "challenge-string"
    )
    assert challenge is None


# ── Tenant isolation ─────────────────────────────────────────────────────────


def test_messages_tenant_isolation(db_session, mock_provider):
    t_svc = TenantService(db_session)
    t1 = t_svc.create(TenantCreate(name="T1", subdomain="wat1", contact_email="a@a.com"))
    t2 = t_svc.create(TenantCreate(name="T2", subdomain="wat2", contact_email="b@b.com"))

    WhatsAppAccountService(db_session).create(
        t1.id,
        WhatsAppAccountCreate(phone_number_id="t1pnid", display_phone_number="918111111111"),
    )

    WhatsAppService(db_session).send_text(
        t1.id, SendTextRequest(to_phone="919000000000", body="t1 only")
    )

    items, total = WhatsAppService(db_session).list_messages(t2.id)
    assert total == 0
    items, total = WhatsAppService(db_session).list_messages(t1.id)
    assert total == 1


# ── Real Meta payload shape parsing ──────────────────────────────────────────


def test_meta_real_payload_parsing(db_session, mock_provider, tenant, client, account):
    """The mock provider delegates to MetaCloudProvider when payload has 'entry'."""
    payload = {
        "object": "whatsapp_business_account",
        "entry": [
            {
                "id": "WABA_ID",
                "changes": [
                    {
                        "value": {
                            "messaging_product": "whatsapp",
                            "metadata": {
                                "display_phone_number": "918888888888",
                                "phone_number_id": account.phone_number_id,
                            },
                            "contacts": [{"profile": {"name": "Rakesh"}, "wa_id": "9876543210"}],
                            "messages": [
                                {
                                    "from": "9876543210",
                                    "id": "wamid.REAL_001",
                                    "timestamp": "1700000000",
                                    "text": {"body": "Real Meta payload"},
                                    "type": "text",
                                }
                            ],
                        },
                        "field": "messages",
                    }
                ],
            }
        ],
    }
    counts = WhatsAppService(db_session).handle_webhook(payload)
    assert counts == {"received": 1, "statuses": 0}
    items, _ = WhatsAppService(db_session).list_messages(
        tenant.id, direction=MessageDirection.INBOUND.value
    )
    assert items[0].content == "Real Meta payload"
    assert items[0].wa_message_id == "wamid.REAL_001"
    assert items[0].client_id == client.id
