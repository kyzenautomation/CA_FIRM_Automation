"""Provider factory — picks the right implementation based on config."""

from functools import lru_cache

from core.config import settings
from modules.whatsapp_engine.providers.base import WhatsAppProvider
from modules.whatsapp_engine.providers.evolution import EvolutionProvider
from modules.whatsapp_engine.providers.meta import MetaCloudProvider
from modules.whatsapp_engine.providers.mock import MockProvider


_OVERRIDE: WhatsAppProvider | None = None


def set_provider_override(provider: WhatsAppProvider | None) -> None:
    """Test hook: force a specific provider instance regardless of settings.

    Pass None to clear. The service layer reads `get_provider()`, so swapping
    in a MockProvider here lets tests inspect the outbox.
    """
    global _OVERRIDE
    _OVERRIDE = provider
    get_provider.cache_clear()


@lru_cache(maxsize=1)
def get_provider() -> WhatsAppProvider:
    if _OVERRIDE is not None:
        return _OVERRIDE

    name = settings.whatsapp_provider
    if name == "meta":
        return MetaCloudProvider()
    if name == "evolution":
        return EvolutionProvider()
    return MockProvider()
