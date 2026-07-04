from datetime import datetime, timedelta, timezone

from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.article import Article


async def cleanup_non_quality_articles(db: AsyncSession, retention_days: int = 30) -> int:
    cutoff = datetime.now(timezone.utc) - timedelta(days=retention_days)
    result = await db.execute(
        delete(Article).where(
            Article.is_quality == False,
            Article.fetched_at < cutoff,
        )
    )
    await db.commit()
    return result.rowcount or 0
