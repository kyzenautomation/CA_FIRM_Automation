"""Tenants module definition — registered with core.module_registry."""

from core.module_registry import ModuleDefinition
from modules.tenants.router import router

module = ModuleDefinition(
    name="tenants",
    display_name="Tenants (CA Firms)",
    version="0.1.0",
    enabled_flag="module_tenants",
    router=router,
    requires=[],
)
