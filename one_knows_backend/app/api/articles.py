import math
from datetime import date, datetime, time, timedelta
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from ..database import get_db
from ..models.article import Article
from ..schemas import ArticleListOut, ArticleOut

router = APIRouter(prefix="/api/v1/articles", tags=["articles"])


def _article_to_out(article: Article) -> ArticleOut:
    return ArticleOut(
        id=article.id,
        source_id=article.source_id,
        source_name=article.source.name if article.source else None,
        source_slug=article.source.slug if article.source else None,
        title=article.title,
        url=article.url,
        author=article.author,
        summary=article.summary_cn or article.summary,
        summary_cn=article.summary_cn,
        published_at=article.published_at,
        quality_score=float(article.quality_score) if article.quality_score is not None else None,
        is_quality=article.is_quality,
        keywords=article.keywords or [],
        categories=article.categories or [],
        quality_detail=article.quality_detail,
        created_at=article.created_at,
    )


@router.get("", response_model=ArticleListOut)
async def list_articles(
    page: int = Query(1, ge=1, description="Page number, starting at 1"),
    size: int = Query(20, ge=1, le=100, description="Page size"),
    source: str | None = Query(None, description="Comma-separated source slugs"),
    keyword: str | None = Query(None, description="Exact keyword filter"),
    category: str | None = Query(None, description="Comma-separated category slugs"),
    quality_only: bool = Query(True, description="Only return quality articles"),
    date_from: date | None = Query(None, description="Start date, YYYY-MM-DD"),
    date_to: date | None = Query(None, description="End date, YYYY-MM-DD"),
    db: AsyncSession = Depends(get_db),
):
    query = select(Article).options(joinedload(Article.source), joinedload(Article.quality_detail))

    if quality_only:
        query = query.where(Article.is_quality == True)
    if source:
        from ..models.source import Source

        query = query.join(Source, Article.source_id == Source.id)
        query = query.where(Source.slug.in_([item.strip() for item in source.split(",")]))
    if keyword:
        query = query.where(Article.keywords.contains([keyword]))
    if category:
        conditions = [Article.categories.contains([item.strip()]) for item in category.split(",")]
        query = query.where(or_(*conditions))
    if date_from:
        query = query.where(Article.published_at >= datetime.combine(date_from, time.min))
    if date_to:
        query = query.where(Article.published_at < datetime.combine(date_to + timedelta(days=1), time.min))

    total = (await db.execute(select(func.count()).select_from(query.subquery()))).scalar() or 0
    result = await db.execute(
        query.order_by(
            Article.published_at.desc().nullslast(),
            Article.quality_score.desc().nullslast(),
        )
        .offset((page - 1) * size)
        .limit(size)
    )
    items = [_article_to_out(article) for article in result.unique().scalars().all()]
    return ArticleListOut(items=items, total=total, page=page, size=size, pages=math.ceil(total / size) if total else 1)


@router.get("/search", response_model=ArticleListOut)
async def search_articles(
    q: str = Query(..., min_length=1, description="Search query"),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    search_term = f"%{q}%"
    query = (
        select(Article)
        .options(joinedload(Article.source), joinedload(Article.quality_detail))
        .where(or_(Article.title.ilike(search_term), Article.summary.ilike(search_term), Article.summary_cn.ilike(search_term)))
        .where(Article.is_quality == True)
    )
    total = (await db.execute(select(func.count()).select_from(query.subquery()))).scalar() or 0
    result = await db.execute(
        query.order_by(Article.published_at.desc().nullslast())
        .offset((page - 1) * size)
        .limit(size)
    )
    return ArticleListOut(
        items=[_article_to_out(article) for article in result.unique().scalars().all()],
        total=total,
        page=page,
        size=size,
        pages=math.ceil(total / size) if total else 1,
    )


@router.get("/{article_id}", response_model=ArticleOut)
async def get_article(article_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Article)
        .options(joinedload(Article.source), joinedload(Article.quality_detail))
        .where(Article.id == UUID(article_id))
    )
    article = result.unique().scalar_one_or_none()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    return _article_to_out(article)
