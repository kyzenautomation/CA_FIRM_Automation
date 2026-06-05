"""
Structured logging via structlog — JSON in production, human-readable locally.

Use everywhere instead of print():
    from core.logging import get_logger
    logger = get_logger(__name__)
    logger.info("client_created", client_id=cid, tenant_id=tid)
"""

import logging
import sys

import structlog

from core.config import settings


def configure_logging() -> None:
    """Set up structlog. Call once at app startup."""
    log_level = getattr(logging, settings.log_level)

    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=log_level,
    )

    shared_processors = [
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.stdlib.add_logger_name,
        structlog.processors.StackInfoRenderer(),
    ]

    if settings.is_local:
        # Pretty colors for the terminal
        renderer = structlog.dev.ConsoleRenderer(colors=True)
    else:
        # JSON for log aggregators (Datadog, CloudWatch, etc.)
        renderer = structlog.processors.JSONRenderer()

    structlog.configure(
        processors=[*shared_processors, renderer],
        wrapper_class=structlog.make_filtering_bound_logger(log_level),
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str | None = None) -> structlog.stdlib.BoundLogger:
    return structlog.get_logger(name)
