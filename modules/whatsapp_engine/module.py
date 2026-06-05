"""WhatsApp Engine module definition."""

from core.module_registry import ModuleDefinition
from modules.whatsapp_engine.router import router

module = ModuleDefinition(
    name="whatsapp_engine",
    display_name="WhatsApp Engine",
    version="0.1.0",
    enabled_flag="module_whatsapp",
    router=router,
    requires=["tenants", "client_manager"],
)
