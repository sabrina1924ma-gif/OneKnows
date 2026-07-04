import re
from collections import Counter

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.article import Article
from .category_system import classify_by_keywords

STOPWORDS = {
    "about",
    "after",
    "from",
    "into",
    "that",
    "this",
    "with",
    "your",
}


def extract_keywords_from_text(text: str, limit: int = 5) -> list[str]:
    words = re.findall(r"[A-Za-z][A-Za-z0-9_-]{2,}", text.lower())
    counts = Counter(word for word in words if word not in STOPWORDS)
    return [word for word, _ in counts.most_common(limit)]


async def extract_keywords(db: AsyncSession) -> int:
    result = await db.execute(
        select(Article.id, Article.title, Article.summary, Article.raw_content)
        .where(Article.keywords == [])
        .limit(200)
    )
    rows = result.all()
    count = 0
    for article_id, title, summary, raw_content in rows:
        keywords = extract_keywords_from_text(" ".join([title or "", summary or "", raw_content or ""]))
        if not keywords:
            continue
        await db.execute(
            update(Article)
            .where(Article.id == article_id)
            .values(keywords=keywords, categories=classify_by_keywords(keywords))
        )
        count += 1

    if count:
        await db.commit()
    return count
