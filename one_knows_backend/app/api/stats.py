from datetime import datetime, timedelta
from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models.article import Article
from ..models.source import Source
from ..schemas import StatsOut, KeywordTrendOut, CategoryInfo
from ..services.category_system import CATEGORIES

router = APIRouter(prefix="/api/v1/stats", tags=["stats"])


@router.get("", response_model=StatsOut)
async def get_stats(db: AsyncSession = Depends(get_db)):
    # 鎬绘枃绔犳暟
    total_result = await db.execute(select(func.count(Article.id)))
    total_articles = total_result.scalar()

    # 楂樿川閲忔枃绔犳暟
    quality_result = await db.execute(
        select(func.count(Article.id)).where(Article.is_quality == True)
    )
    quality_articles = quality_result.scalar()

    # 淇℃伅婧愭暟
    source_result = await db.execute(select(func.count(Source.id)))
    sources_count = source_result.scalar()

    # 浠婃棩囩珷
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_result = await db.execute(
        select(func.count(Article.id)).where(Article.fetched_at >= today)
    )
    today_articles = today_result.scalar()

    # 鍒嗙被鍒嗗竷堜粠 JSONB categories 瀛楁缁熻?    category_distribution = {}
    for cat in CATEGORIES:
        count_result = await db.execute(
            select(func.count(Article.id)).where(
                Article.categories.contains([cat["slug"]])
            )
        )
        category_distribution[cat["slug"]] = count_result.scalar()

    # 鏉ユ簮鍒嗗竷
    source_distribution = {}
    sources = (await db.execute(select(Source))).scalars().all()
    for s in sources:
        count_result = await db.execute(
            select(func.count(Article.id)).where(Article.source_id == s.id)
        )
        source_distribution[s.slug] = count_result.scalar()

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
    """鑾峰彇鍏抽敭璇嶇儹搴﹁秼鍔?""
    now = datetime.utcnow()
    week_ago = now - timedelta(days=7)
    month_ago = now - timedelta(days=30)

    # 鑾峰彇鎵€鏈夐珮璐ㄩ噺囩珷鐨勫叧閿瘝
    result = await db.execute(
        select(Article.keywords).where(Article.is_quality == True)
    )
    all_keywords: dict[str, dict] = {}

    for row in result.scalars():
        if not row:
            continue
        for kw in row:
            if kw not in all_keywords:
                all_keywords[kw] = {"7d": 0, "30d": 0}

    # 鏈€杩?7 澶╃粺璁?    recent_result = await db.execute(
        select(Article.keywords).where(
            Article.is_quality == True,
            Article.fetched_at >= week_ago,
        )
    )
    for row in recent_result.scalars():
        if not row:
            continue
        for kw in row:
            if kw in all_keywords:
                all_keywords[kw]["7d"] += 1

    # 30 澶╃粺璁?    month_result = await db.execute(
        select(Article.keywords).where(
            Article.is_quality == True,
            Article.fetched_at >= month_ago,
        )
    )
    for row in month_result.scalars():
        if not row:
            continue
        for kw in row:
            if kw in all_keywords:
                all_keywords[kw]["30d"] += 1

    # 璁＄畻瓒嬪娍
    trends = []
    for kw, counts in all_keywords.items():
        count_7d = counts["7d"]
        count_30d = counts["30d"]

        if count_7d == 0 and count_30d == 0:
            trend = "new"
        elif count_7d >= count_30d * 0.3:  # 7澶╁崰姣?0%浠ヤ笂 = 涓婂崌
            trend = "up"
        elif count_7d <= count_30d * 0.1:  # 7澶╁崰姣?0%浠ヤ笅 = 涓嬮檷
            trend = "down"
        else:
            trend = "stable"

        trends.append(KeywordTrendOut(
            keyword=kw,
            article_count_7d=count_7d,
            article_count_30d=count_30d,
            trend=trend,
        ))

    # 鎸?7 澶╂暟閲忔帓搴?    trends.sort(key=lambda x: x.article_count_7d, reverse=True)
    return trends[:50]  # Top 50


@router.get("/categories", response_model=list[CategoryInfo])
async def get_categories(db: AsyncSession = Depends(get_db)):
    """鑾峰彇鍒嗙被鍒楄〃鍙婃枃绔犳暟"""
    items = []
    for cat in CATEGORIES:
        count_result = await db.execute(
            select(func.count(Article.id)).where(
                Article.categories.contains([cat["slug"]])
            )
        )
        items.append(CategoryInfo(
            slug=cat["slug"],
            name=cat["name"],
            description=cat["description"],
            article_count=count_result.scalar(),
        ))
    return items
