"""
WhatsApp Engine — inbound/outbound messaging via Evolution API or Meta Cloud API.

Status: not yet built.

Planned files:
    models.py            — Message, Conversation, MessageTemplate
    schemas.py           — Pydantic models
    providers/
        base.py          — abstract WhatsAppProvider interface
        mock.py          — in-memory mock for local dev / tests
        evolution.py     — Evolution API client
        meta.py          — Meta Cloud API client
    service.py           — send_message, route inbound messages
    repository.py        — DB queries
    router.py            — webhooks + send endpoints
    module.py            — ModuleDefinition

Provider is selected via WHATSAPP_PROVIDER env var (mock | evolution | meta).
"""
