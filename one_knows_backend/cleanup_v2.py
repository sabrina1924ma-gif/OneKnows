import asyncio
import os
import sys

from sqlalchemy import delete, select

sys.path.insert(0, os.path.dirname(__file__))

from app.database import async_session, init_db  # noqa: E402
from app.models.article import Article  # noqa: E402
from app.models.source import Source  # noqa: E402

OLD_SLUGS = {"huggingface", "rss-blogs", "juejin", "csdn", "oschina"}


async def main() -> None:
    await init_db()
    async with async_session() as db:
        result = await db.execute(select(Source))
        sources = result.scalars().all()
        deleted = 0
        for source in sources:
            if source.slug in OLD_SLUGS:
                source.enabled = False
                article_result = await db.execute(delete(Article).where(Article.source_id == source.id))
                deleted += article_result.rowcount or 0
        await db.commit()
    print(f"Disabled old sources and deleted {deleted} legacy articles.")


if __name__ == "__main__":
    asyncio.run(main())
