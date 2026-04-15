"""
Background job scheduler using APScheduler.

Runs periodic stock-level checks and dispatches alerts.
"""

import logging

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from app.config import get_settings
from app.database import async_session_factory
from app.services.alert_engine import check_and_alert
from app.services.report_service import (
    export_report_excel,
    export_report_pdf,
    generate_restock_report,
)

logger = logging.getLogger(__name__)
settings = get_settings()

scheduler = AsyncIOScheduler()


async def _scheduled_stock_check() -> None:
    """Job: check inventory levels and send alerts."""
    logger.info("⏰ Running scheduled stock check…")
    async with async_session_factory() as db:
        try:
            result = await check_and_alert(db)
            await db.commit()
            logger.info(f"Stock check result: {result}")
        except Exception:
            await db.rollback()
            logger.exception("Scheduled stock check failed")


async def _scheduled_restock_report() -> None:
    """Job: generate weekly restock report."""
    logger.info("📊 Generating scheduled restock report…")
    async with async_session_factory() as db:
        try:
            report = await generate_restock_report(db)
            if report.total_items > 0:
                export_report_excel(report)
                export_report_pdf(report)
                logger.info(f"Restock report generated: {report.total_items} items")
            else:
                logger.info("No items need restocking — report skipped.")
        except Exception:
            logger.exception("Scheduled report generation failed")


def start_scheduler() -> None:
    """Register jobs and start the scheduler."""
    # Stock check — runs every N minutes
    scheduler.add_job(
        _scheduled_stock_check,
        trigger=IntervalTrigger(minutes=settings.ALERT_CHECK_INTERVAL_MINUTES),
        id="stock_check",
        name="Periodic Stock Level Check",
        replace_existing=True,
    )

    # Weekly restock report (parsed from cron string: default Monday 8 AM)
    parts = settings.RESTOCK_REPORT_SCHEDULE_CRON.split()
    if len(parts) == 5:
        from apscheduler.triggers.cron import CronTrigger

        scheduler.add_job(
            _scheduled_restock_report,
            trigger=CronTrigger(
                minute=parts[0],
                hour=parts[1],
                day=parts[2],
                month=parts[3],
                day_of_week=parts[4],
            ),
            id="restock_report",
            name="Weekly Restock Report",
            replace_existing=True,
        )

    scheduler.start()
    logger.info("🚀 Scheduler started with periodic stock checks and report generation.")


def stop_scheduler() -> None:
    """Gracefully shut down the scheduler."""
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("Scheduler stopped.")
