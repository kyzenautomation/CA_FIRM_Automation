"""
APScheduler-based job runner.

Run as a separate process: python -m workers.scheduler

Modules register their jobs via register_jobs(). Each module's scheduler.py
defines its jobs; this file just sets up the scheduler and starts it.
"""

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

from core.config import settings
from core.logging import configure_logging, get_logger

configure_logging()
logger = get_logger(__name__)


def build_scheduler() -> BlockingScheduler:
    scheduler = BlockingScheduler(
        timezone="Asia/Kolkata",
        job_defaults={
            "coalesce": True,           # collapse missed runs into one
            "max_instances": 1,         # don't overlap a job with itself
            "misfire_grace_time": 300,  # 5 min grace if a job is late
        },
    )
    return scheduler


def register_jobs(scheduler: BlockingScheduler) -> None:
    """Each enabled module registers its jobs here."""

    if settings.module_deadline_engine:
        try:
            from modules.deadline_engine.scheduler import send_deadline_reminders

            scheduler.add_job(
                send_deadline_reminders,
                trigger=CronTrigger(hour=9, minute=0),
                id="deadline_daily_reminders",
            )
            logger.info("job_registered", id="deadline_daily_reminders")
        except ImportError:
            logger.warning("deadline_engine_scheduler_unavailable")

    # Heartbeat job so we know the scheduler is alive
    scheduler.add_job(
        heartbeat,
        trigger=CronTrigger(minute="*/15"),
        id="heartbeat",
    )


def heartbeat() -> None:
    logger.info("scheduler_heartbeat", env=settings.app_env)


def main() -> None:
    scheduler = build_scheduler()
    register_jobs(scheduler)
    logger.info("scheduler_starting", jobs=[j.id for j in scheduler.get_jobs()])
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("scheduler_stopped")


if __name__ == "__main__":
    main()
