"""
Database setup — works with SQLite (local) and PostgreSQL (production).

The same code talks to both. Switch via DATABASE_URL in .env.

Usage in routes / services:
    from core.dependencies import get_db
    def my_route(db: Session = Depends(get_db)): ...
"""

from collections.abc import Generator
from typing import Any

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.pool import NullPool, QueuePool

from core.config import settings


def _build_engine_kwargs() -> dict[str, Any]:
    """SQLite needs different settings than PostgreSQL."""
    kwargs: dict[str, Any] = {"echo": settings.database_echo}

    if settings.is_sqlite:
        kwargs.update(
            {
                "connect_args": {"check_same_thread": False},
                "poolclass": NullPool,  # SQLite + threads = avoid connection pooling issues
            }
        )
    else:
        kwargs.update(
            {
                "poolclass": QueuePool,
                "pool_size": settings.database_pool_size,
                "max_overflow": settings.database_max_overflow,
                "pool_pre_ping": True,  # detect dead connections (production reliability)
                "pool_recycle": 3600,
            }
        )
    return kwargs


engine = create_engine(settings.database_url, **_build_engine_kwargs())

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """All ORM models inherit from this. Alembic discovers tables via Base.metadata."""

    pass


def get_db_session() -> Generator[Session, None, None]:
    """
    Yield a DB session and ensure it closes.
    Used by FastAPI's `Depends(get_db_session)`.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """
    Create all tables. Used in tests and for first-time local setup.
    In production, always use Alembic migrations instead.
    """
    # Import all models so Base.metadata knows about them
    from core import _model_registry  # noqa: F401

    Base.metadata.create_all(bind=engine)
