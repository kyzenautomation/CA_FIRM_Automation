"""
FastAPI application factory.

Run locally: uvicorn api.main:app --reload
Run prod:    uvicorn api.main:app --host 0.0.0.0 --port 8000 --workers 4

"""


from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from api.middleware.request_logging import RequestLoggingMiddleware
from core.config import settings
from core.exceptions import (
    KyzenError,
    kyzen_exception_handler,
    unhandled_exception_handler,
)
from core.logging import configure_logging, get_logger
from core.module_registry import discover_modules
from core.redis_client import health_check as redis_health

configure_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown hooks for all enabled modules."""
    logger.info("app_starting", env=settings.app_env, debug=settings.debug)

    registry = discover_modules()
    enabled = registry.enabled()
    logger.info(
        "modules_loaded",
        enabled=[m.name for m in enabled],
        count=len(enabled),
    )

    for module in enabled:
        if module.router:
            app.include_router(module.router, prefix=settings.api_v1_prefix)
            logger.debug("router_mounted", module=module.name)
        if module.on_startup:
            result = module.on_startup()
            if hasattr(result, "__await__"):
                await result

    yield

    for module in enabled:
        if module.on_shutdown:
            result = module.on_shutdown()
            if hasattr(result, "__await__"):
                await result
    logger.info("app_shutdown")


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        debug=settings.debug,
        lifespan=lifespan,
        docs_url="/docs" if not settings.is_production else None,
        redoc_url="/redoc" if not settings.is_production else None,
    )

    # Register X-Tenant-ID as an API key scheme so it appears in the
    # Swagger UI "Authorize" dialog and is sent automatically with every request.
    def _custom_openapi():
        if app.openapi_schema:
            return app.openapi_schema
        from fastapi.openapi.utils import get_openapi
        schema = get_openapi(
            title=app.title,
            version=app.version,
            routes=app.routes,
        )
        schema.setdefault("components", {}).setdefault("securitySchemes", {})["TenantID"] = {
            "type": "apiKey",
            "in": "header",
            "name": "X-Tenant-ID",
            "description": "Paste the tenant UUID returned by the seed script",
        }
        schema["security"] = [{"TenantID": []}]
        app.openapi_schema = schema
        return schema

    app.openapi = _custom_openapi

    # CORS — tighten this in production
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"] if settings.is_local else [],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.add_middleware(RequestLoggingMiddleware)

    app.add_exception_handler(KyzenError, kyzen_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)

    @app.get("/health", tags=["health"])
    def health() -> dict:
        return {
            "status": "ok",
            "app": settings.app_name,
            "env": settings.app_env,
            "redis": "ok" if redis_health() else "down",
        }

    @app.get("/", tags=["health"])
    def root() -> dict:
        return {"message": f"{settings.app_name} API", "docs": "/docs", "frontend": "/app/"}

    # Static frontend (single-file React app served at /app/).
    frontend_dir = Path(__file__).resolve().parent.parent / "frontend"
    if frontend_dir.is_dir():
        app.mount("/app", StaticFiles(directory=frontend_dir, html=True), name="frontend")

    return app


app = create_app()
