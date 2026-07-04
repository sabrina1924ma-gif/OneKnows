import hashlib

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.article import Article


def url_hash(url: str) -> str:
    return hashlib.sha256(url.strip().encode("utf-8")).hexdigest()


async def is_duplicate(db: AsyncSession, url: str) -> bool:
    result = await db.execute(select(Article.id).where(Article.url_hash == url_hash(url)))
    return result.scalar_one_or_none() is not None
