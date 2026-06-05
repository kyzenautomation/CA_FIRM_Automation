"""
Module registry — the heart of the modular architecture.

Each business module exposes a `ModuleDefinition` describing itself.
api/main.py iterates the registry and mounts only the enabled ones.

To add a new module:
    1. Create modules/your_module/module.py with a `module: ModuleDefinition`.
    2. Add MODULE_YOUR_MODULE flag to .env and core/config.py.
    3. Register it in `discover_modules()` below.
"""

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from fastapi import APIRouter

from core.config import settings
from core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class ModuleDefinition:
    """
    Describes one feature module. Every module's module.py exports one of these.
    """

    name: str
    """Short identifier — e.g. 'client_manager'."""

    display_name: str
    """Human-readable name shown in logs / admin UI."""

    version: str
    """Module version — bump on schema or breaking changes."""

    enabled_flag: str
    """Name of the settings attribute that controls this module (e.g. 'module_client_manager')."""

    router: APIRouter | None = None
    """FastAPI router with all endpoints for this module."""

    requires: list[str] = field(default_factory=list)
    """Other modules this depends on — startup fails if a required module is disabled."""

    on_startup: Callable[[], Any] | None = None
    """Optional async or sync function called at app startup."""

    on_shutdown: Callable[[], Any] | None = None
    """Optional cleanup hook called at app shutdown."""

    @property
    def is_enabled(self) -> bool:
        return bool(getattr(settings, self.enabled_flag, False))


class ModuleRegistry:
    """Holds all module definitions. Single source of truth."""

    def __init__(self) -> None:
        self._modules: dict[str, ModuleDefinition] = {}

    def register(self, module: ModuleDefinition) -> None:
        if module.name in self._modules:
            raise ValueError(f"Module '{module.name}' already registered")
        self._modules[module.name] = module
        logger.debug("module_registered", name=module.name, enabled=module.is_enabled)

    def get(self, name: str) -> ModuleDefinition | None:
        return self._modules.get(name)

    def all(self) -> list[ModuleDefinition]:
        return list(self._modules.values())

    def enabled(self) -> list[ModuleDefinition]:
        return [m for m in self._modules.values() if m.is_enabled]

    def validate_dependencies(self) -> None:
        """Fail fast at startup if an enabled module's deps are disabled."""
        enabled_names = {m.name for m in self.enabled()}
        for module in self.enabled():
            missing = [dep for dep in module.requires if dep not in enabled_names]
            if missing:
                raise RuntimeError(
                    f"Module '{module.name}' requires {missing} but they are disabled"
                )


registry = ModuleRegistry()


def discover_modules() -> ModuleRegistry:
    """
    Import every module's module.py so its ModuleDefinition is registered.

    Wrapped in try/except so a module that's not built yet doesn't crash startup —
    the registry simply won't know about it.
    """
    # Foundational
    try:
        from modules.tenants.module import module as _tenants

        registry.register(_tenants)
    except ImportError as e:
        logger.warning("module_import_failed", module="tenants", error=str(e))

    # Feature modules
    for module_path, name in [
        ("modules.client_manager.module", "client_manager"),
        ("modules.deadline_engine.module", "deadline_engine"),
        ("modules.whatsapp_engine.module", "whatsapp_engine"),
        ("modules.ai_brain.module", "ai_brain"),
        ("modules.document_vault.module", "document_vault"),
        ("modules.local_vault.module", "local_vault"),
        ("modules.billing.module", "billing"),
    ]:
        try:
            mod = __import__(module_path, fromlist=["module"])
            registry.register(mod.module)
        except ImportError:
            logger.debug("module_not_built_yet", module=name)

    registry.validate_dependencies()
    return registry
