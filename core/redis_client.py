"""
Redis client — uses fakeredis locally (zero install) or real Redis in production.

Switch via REDIS_MODE in .env (fake | real).

Usage:
    from core.redis_client import get_redis
    redis = get_redis()
    redis.set("key", "value", ex=60)
"""

from functools import lru_cache
from typing import Any

from core.config import settings


@lru_cache
def get_redis() -> Any:
    """
    Return a Redis-like client. Same API for fake and real.
    Cached so the whole app shares one instance.
    """
    if settings.redis_mode == "fake":
        import fakeredis

        return fakeredis.FakeRedis(decode_responses=True)

    import redis

    return redis.Redis.from_url(
        settings.redis_url,
        decode_responses=True,
        socket_connect_timeout=5,
        socket_timeout=5,
        retry_on_timeout=True,
    )


def health_check() -> bool:
    """Ping Redis. Use in /health endpoint."""
    try:
        return bool(get_redis().ping())
    except Exception:
        return False
