import json
import logging
from typing import Optional

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import settings
from ..models.article import Article, QualityScore
from .category_system import CATEGORIES, classify_by_keywords
from .keyword_service import extract_keywords_from_text

logger = logging.getLogger(__name__)

SCORING_PROMPT = "Score AI articles from 0 to 40 and return JSON."


def _parse_scores(content: str) -> list[dict]:
    data = json.loads(content)
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        return data.get("scores", [])
    return []


async def score_articles(
    db: AsyncSession,
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    model: Optional[str] = None,
) -> int:
    del base_url, model
    if not (api_key or settings.DEEPSEEK_API_KEY):
        logger.warning("DEEPSEEK_API_KEY not configured, using local fallback scoring")

    result = await db.execute(
        select(Article).where(Article.quality_score.is_(None)).limit(settings.SCORING_BATCH_SIZE)
    )
    articles = result.scalars().all()

    count = 0
    for article in articles:
        keywords = article.keywords or extract_keywords_from_text(
            " ".join([article.title or "", article.summary or "", article.raw_content or ""])
        )
        categories = article.categories or classify_by_keywords(keywords)
        score = min(40, max(10, len(keywords) * 4 + (5 if article.summary else 0)))
        db.add(
            QualityScore(
                article_id=article.id,
                timeliness=score // 4,
                density=score // 4,
                usefulness=score // 4,
                novelty=score - 3 * (score // 4),
                total_score=score,
                keywords=keywords,
                categories=categories,
                llm_response=json.dumps({"fallback": True}, ensure_ascii=False),
            )
        )
        await db.execute(
            update(Article)
            .where(Article.id == article.id)
            .values(
                quality_score=score,
                is_quality=score >= settings.QUALITY_THRESHOLD,
                keywords=keywords,
                categories=categories,
            )
        )
        count += 1

    if count:
        await db.commit()
    return count
