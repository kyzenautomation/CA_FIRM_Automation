"""
First-time DB setup — create all tables.

Usage: python -m scripts.init_db

Use this for local dev. In production, use Alembic migrations:
    alembic upgrade head
"""

from core.database import init_db
from core.logging import configure_logging, get_logger

configure_logging()
logger = get_logger(__name__)


def main() -> None:
    logger.info("db_init_starting")
    init_db()
    logger.info("db_init_complete")


if __name__ == "__main__":
    main()
