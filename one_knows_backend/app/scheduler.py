import logging
from datetime import date, timedelta

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger

from .config import settings
from .database import async_session
from .services.cleanup_service import cleanup_non_quality_articles
from .services.fetcher_service import run_all_fetchers
from .services.keyword_service import extract_keywords
from .services.report_service import generate_daily_report
from .services.scoring_service import score_articles
from .services.summary_service import generate_chinese_summaries

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler(timezone=settings.DAILY_REPORT_TIMEZONE)


async def _run_fetch_cycle() -> None:
    try:
        fetched = await run_all_fetchers()
        logger.info("Scheduled fetch saved %s articles", fetched)
        async with async_session() as db:
            await generate_chinese_summaries(db)
            await extract_keywords(db)
    except Exception:
        logger.exception("Scheduled fetch failed")


async def _run_scoring() -> int:
    async with async_session() as db:
        return await score_articles(db)


async def _run_daily_report() -> None:
    async with async_session() as db:
        await generate_daily_report(db, date.today() - timedelta(days=1))


async def _run_cleanup() -> None:
    async with async_session() as db:
        await cleanup_non_quality_articles(db)


def start_scheduler() -> None:
    if scheduler.running:
        return
    scheduler.add_job(
        _run_fetch_cycle,
        IntervalTrigger(seconds=settings.DEFAULT_CRAWL_INTERVAL),
        id="fetch_cycle",
        replace_existing=True,
    )
    scheduler.add_job(
        _run_scoring,
        IntervalTrigger(minutes=30),
        id="score_articles",
        replace_existing=True,
    )
    scheduler.add_job(
        _run_daily_report,
        CronTrigger(hour=settings.DAILY_REPORT_HOUR, minute=0),
        id="daily_report",
        replace_existing=True,
    )
    scheduler.start()


def stop_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
