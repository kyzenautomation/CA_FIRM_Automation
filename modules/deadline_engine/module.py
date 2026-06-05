"""Deadline Engine module definition."""

from core.module_registry import ModuleDefinition
from modules.deadline_engine.router import router

module = ModuleDefinition(
    name="deadline_engine",
    display_name="Deadline Engine",
    version="0.1.0",
    enabled_flag="module_deadline_engine",
    router=router,
    requires=["tenants", "client_manager"],
)
