from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from ..database import get_db
from ..models.article import Article
from ..models.user import Bookmark
from ..schemas import ArticleOut, BookmarkOut

router = APIRouter(prefix="/api/v1/bookmarks", tags=["bookmarks"])

DEFAULT_USER_ID = "00000000-0000-0000-0000-000000000001"


def _article_out(article: Article) -> ArticleOut:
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
        created_at=article.created_at,
    )


@router.get("", response_model=list[BookmarkOut])
async def list_bookmarks(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Bookmark)
        .options(joinedload(Bookmark.article).joinedload(Article.source))
        .where(Bookmark.user_id == UUID(DEFAULT_USER_ID))
        .order_by(Bookmark.created_at.desc())
    )
    return [
        BookmarkOut(id=item.id, article=_article_out(item.article), created_at=item.created_at)
        for item in result.unique().scalars().all()
    ]


@router.post("", status_code=201)
async def add_bookmark(article_id: str, db: AsyncSession = Depends(get_db)):
    article_uuid = UUID(article_id)
    article = await db.execute(select(Article.id).where(Article.id == article_uuid))
    if not article.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Article not found")

    existing = await db.execute(
        select(Bookmark).where(
            Bookmark.user_id == UUID(DEFAULT_USER_ID),
            Bookmark.article_id == article_uuid,
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Already bookmarked")

    bookmark = Bookmark(user_id=UUID(DEFAULT_USER_ID), article_id=article_uuid)
    db.add(bookmark)
    await db.commit()
    await db.refresh(bookmark)
    return {"message": "Bookmarked", "id": str(bookmark.id)}


@router.delete("/{bookmark_id}")
async def remove_bookmark(bookmark_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Bookmark).where(Bookmark.id == UUID(bookmark_id)))
    bookmark = result.scalar_one_or_none()
    if not bookmark:
        raise HTTPException(status_code=404, detail="Bookmark not found")
    await db.delete(bookmark)
    await db.commit()
    return {"message": "Removed"}
