"""Local Vault module definition."""

from core.module_registry import ModuleDefinition
from modules.local_vault.router import router

module = ModuleDefinition(
    name="local_vault",
    display_name="Local Document Vault",
    version="0.1.0",
    enabled_flag="module_local_vault",
    router=router,
    requires=["tenants", "client_manager"],
)
