"""APScheduler job functions for the deadline engine."""

from datetime import date, timedelta

from core.database import SessionLocal
from core.logging import get_logger

logger = get_logger(__name__)

REMINDER_WINDOW_DAYS = 7


def send_deadline_reminders() -> None:
    """
    Daily job (9 AM IST): log all PENDING deadlines due within REMINDER_WINDOW_DAYS.

    When whatsapp_engine is built, replace the logger.info calls with
    WhatsApp message dispatch to the client's phone number.
    """
    db = SessionLocal()
    try:
        from modules.deadline_engine.repository import ClientDeadlineRepository

        repo = ClientDeadlineRepository(db)
        today = date.today()
        upcoming = repo.get_upcoming(due_before=today + timedelta(days=REMINDER_WINDOW_DAYS))

        for deadline in upcoming:
            days_left = (deadline.due_date - today).days
            logger.info(
                "deadline_reminder",
                tenant_id=deadline.tenant_id,
                client_id=deadline.client_id,
                title=deadline.title,
                due_date=str(deadline.due_date),
                days_left=days_left,
            )

        logger.info("reminder_job_complete", total=len(upcoming))
    finally:
        db.close()
