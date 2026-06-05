"""Client Manager module definition."""

from core.module_registry import ModuleDefinition
from modules.client_manager.router import router

module = ModuleDefinition(
    name="client_manager",
    display_name="Client Manager",
    version="0.1.0",
    enabled_flag="module_client_manager",
    router=router,
    requires=["tenants"],
)
