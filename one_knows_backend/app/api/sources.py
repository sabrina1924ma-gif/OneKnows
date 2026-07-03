from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models.source import Source
from ..models.article import Article
from ..schemas import SourceOut, SourceUpdate

router = APIRouter(prefix="/api/v1/sources", tags=["sources"])


@router.get("", response_model=list[SourceOut])
async def list_sources(db: AsyncSession = Depends(get_db)):
    query = select(Source).order_by(Source.name)
    result = await db.execute(query)
    sources = result.scalars().all()

    items = []
    for s in sources:
        # 缁熻囩珷鏁?        count_result = await db.execute(
            select(func.count(Article.id)).where(Article.source_id == s.id)
        )
        article_count = count_result.scalar()
        items.append(SourceOut(
            id=s.id,
            name=s.name,
            slug=s.slug,
            type=s.type,
            url=s.url,
            enabled=s.enabled,
            crawl_interval=s.crawl_interval,
            last_crawled_at=s.last_crawled_at,
            article_count=article_count,
        ))
    return items


@router.patch("/{source_id}", response_model=SourceOut)
async def update_source(
    source_id: str,
    data: SourceUpdate,
    db: AsyncSession = Depends(get_db),
):
    from uuid import UUID
    from fastapi import HTTPException

    result = await db.execute(select(Source).where(Source.id == UUID(source_id)))
    source = result.scalar_one_or_none()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")

    if data.enabled is not None:
        source.enabled = data.enabled
    if data.crawl_interval is not None:
        source.crawl_interval = data.crawl_interval

    await db.commit()
    await db.refresh(source)
    return SourceOut(
        id=source.id,
        name=source.name,
        slug=source.slug,
        type=source.type,
        url=source.url,
        enabled=source.enabled,
        crawl_interval=source.crawl_interval,
        last_crawled_at=source.last_crawled_at,
    )
