from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from ..database import get_db
from ..models.user import Bookmark
from ..models.article import Article
from ..schemas import BookmarkOut, ArticleOut

router = APIRouter(prefix="/api/v1/bookmarks", tags=["bookmarks"])

# V1: 绠€鍖栧鐞嗭紝榛樿ㄦ埛 ID 鍥哄畾堝悗缁姞璁よ瘉鍚庢浛鎹級
DEFAULT_USER_ID = "00000000-0000-0000-0000-000000000001"


@router.get("", response_model=list[BookmarkOut])
async def list_bookmarks(db: AsyncSession = Depends(get_db)):
    from uuid import UUID
    query = (
        select(Bookmark)
        .options(joinedload(Bookmark.article).joinedload(Article.source))
        .where(Bookmark.user_id == UUID(DEFAULT_USER_ID))
        .order_by(Bookmark.created_at.desc())
    )
    result = await db.execute(query)
    bookmarks = result.unique().scalars().all()

    items = []
    for bm in bookmarks:
        a = bm.article
        items.append(BookmarkOut(
            id=bm.id,
            article=ArticleOut(
                id=a.id,
                source_id=a.source_id,
                source_name=a.source.name if a.source else None,
                source_slug=a.source.slug if a.source else None,
                title=a.title,
                url=a.url,
                author=a.author,
                summary=a.summary,
                published_at=a.published_at,
                quality_score=a.quality_score,
                is_quality=a.is_quality,
                keywords=a.keywords or [],
                categories=a.categories or [],
                created_at=a.created_at,
            ),
            created_at=bm.created_at,
        ))
    return items


@router.post("", status_code=201)
async def add_bookmark(article_id: str, db: AsyncSession = Depends(get_db)):
    from uuid import UUID
    from fastapi import HTTPException

    # 妫€鏌ユ枃绔犳槸鍚﹀瓨鍦?    article = await db.execute(select(Article).where(Article.id == UUID(article_id)))
    if not article.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Article not found")

    # 妫€鏌ユ槸鍚﹀凡鏀惰棌
    existing = await db.execute(
        select(Bookmark).where(
            Bookmark.user_id == UUID(DEFAULT_USER_ID),
            Bookmark.article_id == UUID(article_id),
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Already bookmarked")

    bm = Bookmark(user_id=UUID(DEFAULT_USER_ID), article_id=UUID(article_id))
    db.add(bm)
    await db.commit()
    return {"message": "Bookmarked", "id": str(bm.id)}


@router.delete("/{bookmark_id}")
async def remove_bookmark(bookmark_id: str, db: AsyncSession = Depends(get_db)):
    from uuid import UUID
    from fastapi import HTTPException

    bm = await db.execute(select(Bookmark).where(Bookmark.id == UUID(bookmark_id)))
    bookmark = bm.scalar_one_or_none()
    if not bookmark:
        raise HTTPException(status_code=404, detail="Bookmark not found")

    await db.delete(bookmark)
    await db.commit()
    return {"message": "Removed"}
