from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models.article import Article
from ..models.source import Source
from ..schemas import CategoryInfo, KeywordTrendOut, StatsOut
from ..services.category_system import CATEGORIES

router = APIRouter(prefix="/api/v1/stats", tags=["stats"])


@router.get("", response_model=StatsOut)
async def get_stats(db: AsyncSession = Depends(get_db)):
    total_articles = (await db.execute(select(func.count(Article.id)))).scalar() or 0
    quality_articles = (
        await db.execute(select(func.count(Article.id)).where(Article.is_quality == True))
    ).scalar() or 0
    sources_count = (await db.execute(select(func.count(Source.id)))).scalar() or 0
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_articles = (
        await db.execute(select(func.count(Article.id)).where(Article.fetched_at >= today))
    ).scalar() or 0

    category_distribution = {}
    for category in CATEGORIES:
        category_distribution[category["slug"]] = (
            await db.execute(
                select(func.count(Article.id)).where(Article.categories.contains([category["slug"]]))
            )
        ).scalar() or 0

    source_distribution = {}
    for source in (await db.execute(select(Source))).scalars().all():
        source_distribution[source.slug] = (
            await db.execute(select(func.count(Article.id)).where(Article.source_id == source.id))
        ).scalar() or 0

    return StatsOut(
        total_articles=total_articles,
        quality_articles=quality_articles,
        sources_count=sources_count,
        today_articles=today_articles,
        category_distribution=category_distribution,
        source_distribution=source_distribution,
    )


@router.get("/keywords", response_model=list[KeywordTrendOut])
async def get_keyword_trends(db: AsyncSession = Depends(get_db)):
    now = datetime.utcnow()
    week_ago = now - timedelta(days=7)
    month_ago = now - timedelta(days=30)
    result = await db.execute(select(Article.keywords, Article.fetched_at).where(Article.is_quality == True))

    counts: dict[str, dict[str, int]] = {}
    for keywords, fetched_at in result.all():
        for keyword in keywords or []:
            item = counts.setdefault(keyword, {"7d": 0, "30d": 0})
            if fetched_at and fetched_at >= week_ago:
                item["7d"] += 1
            if fetched_at and fetched_at >= month_ago:
                item["30d"] += 1

    trends = []
    for keyword, item in counts.items():
        trend = "stable"
        if item["7d"] == 0 and item["30d"] == 0:
            trend = "new"
        elif item["30d"] and item["7d"] >= item["30d"] * 0.3:
            trend = "up"
        elif item["30d"] and item["7d"] <= item["30d"] * 0.1:
            trend = "down"
        trends.append(
            KeywordTrendOut(
                keyword=keyword,
                article_count_7d=item["7d"],
                article_count_30d=item["30d"],
                trend=trend,
            )
        )
    return sorted(trends, key=lambda item: item.article_count_7d, reverse=True)[:50]


@router.get("/categories", response_model=list[CategoryInfo])
async def get_categories(db: AsyncSession = Depends(get_db)):
    items = []
    for category in CATEGORIES:
        count = (
            await db.execute(
                select(func.count(Article.id)).where(Article.categories.contains([category["slug"]]))
            )
        ).scalar() or 0
        items.append(CategoryInfo(slug=category["slug"], name=category["name"], description=category["description"], article_count=count))
    return items
