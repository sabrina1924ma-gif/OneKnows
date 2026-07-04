import logging
from datetime import datetime, timezone

from sqlalchemy import select

from ..database import async_session
from ..fetchers.base import _fetcher_registry
from ..models.source import Source

logger = logging.getLogger(__name__)


async def run_all_fetchers() -> int:
    total = 0
    async with async_session() as db:
        result = await db.execute(select(Source).where(Source.enabled == True))
        sources = result.scalars().all()

        for source in sources:
            fetcher_cls = _fetcher_registry.get(source.type)
            if not fetcher_cls:
                logger.warning("No fetcher registered for source type %s", source.type)
                continue

            fetcher = fetcher_cls(source)
            count = await fetcher.run(db)
            source.last_crawled_at = datetime.now(timezone.utc)
            total += count

        await db.commit()
    return total
