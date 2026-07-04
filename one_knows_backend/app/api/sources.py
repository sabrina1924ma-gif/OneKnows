from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models.article import Article
from ..models.source import Source
from ..schemas import SourceOut, SourceUpdate

router = APIRouter(prefix="/api/v1/sources", tags=["sources"])


@router.get("", response_model=list[SourceOut])
async def list_sources(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Source).order_by(Source.name))
    items = []
    for source in result.scalars().all():
        count = (
            await db.execute(select(func.count(Article.id)).where(Article.source_id == source.id))
        ).scalar() or 0
        items.append(SourceOut.model_validate(source, from_attributes=True).model_copy(update={"article_count": count}))
    return items


@router.patch("/{source_id}", response_model=SourceOut)
async def update_source(source_id: str, data: SourceUpdate, db: AsyncSession = Depends(get_db)):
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
    return SourceOut.model_validate(source, from_attributes=True)
