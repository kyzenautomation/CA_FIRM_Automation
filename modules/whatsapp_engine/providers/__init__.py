"""Provider package — pluggable WhatsApp backends.

Three providers are shipped:
- mock:      logs to memory; used in tests and local dev when no number is connected.
- meta:      Meta WhatsApp Cloud API (graph.facebook.com). The real production path.
- evolution: Evolution API (self-hosted unofficial WhatsApp Web bridge). Stub only.

The factory `get_provider()` reads .env settings to pick one. The service layer
holds the chosen provider via a lightweight Protocol — it doesn't care which
implementation it is.
"""

from modules.whatsapp_engine.providers.base import (
    InboundEvent,
    InboundMessage,
    ProviderResult,
    StatusUpdate,
    WhatsAppProvider,
)
from modules.whatsapp_engine.providers.factory import get_provider

__all__ = [
    "InboundEvent",
    "InboundMessage",
    "ProviderResult",
    "StatusUpdate",
    "WhatsAppProvider",
    "get_provider",
]
