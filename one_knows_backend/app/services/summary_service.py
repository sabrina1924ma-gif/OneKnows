import logging

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.article import Article

logger = logging.getLogger(__name__)

SUMMARY_PROMPT = (
    "Summarize each AI article objectively in one concise sentence. "
    "Return a JSON object whose keys are article indexes and values are summaries."
)


async def generate_chinese_summaries(db: AsyncSession) -> int:
    result = await db.execute(
        select(Article.id, Article.title, Article.summary)
        .where(Article.summary_cn.is_(None), Article.title.isnot(None))
        .limit(200)
    )
    rows = result.all()
    count = 0
    for article_id, title, summary in rows:
        text = (summary or title or "").strip()
        if not text:
            continue
        await db.execute(
            update(Article)
            .where(Article.id == article_id)
            .values(summary_cn=text[:200])
        )
        count += 1

    if count:
        await db.commit()
    logger.info("Generated %s fallback summaries", count)
    return count
