"""
囩珷 API ?淇℃伅娴佺殑鏍稿績鏁版嵁鎺ュ彛

鏍稿績鍔熻兘?  1. GET /api/v1/articles ?淇℃伅娴佸垪琛紙鍒嗛〉 + 鏉ユ簮/鍒嗙被/鍏抽敭璇嶇瓫閫?+ 鎺掑簭?  2. GET /api/v1/articles/search ?鍏ㄦ枃鎼滅储堟爣棰?+ 鎽樿妯＄硦鍖归厤?  3. GET /api/v1/articles/:id ?囩珷璇︽儏

鏌ヨ浼樺寲?  - 浣跨敤 joinedload 棰勫姞杞?source 鍏宠仈岄伩鍏?N+1 鏌ヨ
  - JSONB 鍖呭惈鏌ヨ .contains([keyword]) ㄤ簬鍏抽敭璇?鍒嗙被绛涢€?  - subquery 璁℃暟瑰紡閬垮厤涓ゆ鎵ц鐩镐技鏌ヨ
"""

import math
from datetime import date, datetime, time, timedelta, timezone
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from ..database import get_db
from ..models.article import Article
from ..schemas import ArticleOut, ArticleListOut

router = APIRouter(prefix="/api/v1/articles", tags=["articles"])


# ======================== 杈呭姪鍑芥暟 ========================

def _article_to_out(a: Article) -> ArticleOut:
    """
    灏?ORM 瀵硅薄 Article 杞崲涓?Pydantic 杈撳嚭妯″瀷 ArticleOut

    涓轰粈涔堜笉?FastAPI 鐨?response_model 鑷姩杞崲?      鍥犱负 Article.source 鏄叧鑱斿璞★紝闇€瑕佹墜鍔ㄦ彁鍙?source_name / source_slug銆?      鑷姩搴忓垪鍖栦細鍖呭惈鏁翠釜 Source 瀵硅薄屽墠绔彧闇€瑕佽繖涓や釜瀛楁銆?    """
    return ArticleOut(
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
    )


# ======================== 淇℃伅娴佸垪琛?========================

@router.get("", response_model=ArticleListOut)
async def list_articles(
    page: int = Query(1, ge=1, description="椤电爜屼粠 1 寮€濮?),
    size: int = Query(20, ge=1, le=100, description="姣忛〉鏁伴噺"),
    source: str | None = Query(
        None, description="鏉ユ簮绛涢€夛紝鎸?slug 閫楀彿鍒嗛殧屽 'github,huggingface'"
    ),
    keyword: str | None = Query(
        None, description="鍏抽敭璇嶇瓫閫夛紝绮剧‘鍖归厤 JSONB 鏁扮粍涓殑鍏冪礌"
    ),
    category: str | None = Query(
        None, description="鍒嗙被绛涢€夛紝鎸?slug 閫楀彿鍒嗛殧屽 'foundation-models,agents'"
    ),
    quality_only: bool = Query(
        True, description="鏄惁浠呮樉绀洪珮璐ㄩ噺囩珷堥粯璁?true?
    ),
    date_from: date | None = Query(
        None, description="寮€濮嬫棩鏈燂紙鍚級屾牸寮?YYYY-MM-DD"
    ),
    date_to: date | None = Query(
        None, description="缁撴潫鏃ユ湡堝惈夛紝鏍煎紡 YYYY-MM-DD"
    ),
    db: AsyncSession = Depends(get_db),
):
    """
    淇℃伅娴佸垪琛??鍓嶇棣栭〉鐨勬牳蹇冩暟鎹帴鍙?
    鏌ヨ娴佺▼?      1. 鏋勫缓鍩虹鏌ヨ堥鍔犺浇 source 鍏宠仈?      2. 渚濇鍙犲姞杩囨护鏉′欢坬uality_only ?source ?keyword ?category?      3. 鎺掑簭 ?璁℃暟坰ubquery 瑰紡??鍒嗛〉 ?鎵ц
      4. 鎵嬪姩杞崲 ORM 瀵硅薄涓?Pydantic 杈撳嚭
    """

    # ---- 姝ラ 1氬熀纭€鏌ヨ ----
    # joinedload 棰勫姞杞?source 鍏宠仈岄伩鍏嶆瘡涓?Article 閮借Е鍙戜竴娆?SQL
    query = select(Article).options(joinedload(Article.source))

    # ---- 姝ラ 2氬彔鍔犺繃婊?----
    if quality_only:
        query = query.where(Article.is_quality == True)

    if source:
        # 澶氫釜鏉ユ簮ㄩ€楀彿鍒嗛殧歫oin Source 琛ㄥ悗?slug 绛涢€?        slugs = [s.strip() for s in source.split(",")]
        from ..models.source import Source
        query = query.join(Source, Article.source_id == Source.id)
        query = query.where(Source.slug.in_(slugs))

    if keyword:
        # JSONB 鍖呭惈鏌ヨ歬eywords 鏁扮粍涓寘鍚寚瀹氬厓绱?        # PostgreSQL GIN 绱㈠紩浼氬姞閫熸鏌ヨ
        query = query.where(Article.keywords.contains([keyword]))

    if category:
        # JSONB 鍖呭惈鏌ヨ歝ategories 鏁扮粍涓寘鍚换涓€鎸囧畾鍒嗙被
        cats = [c.strip() for c in category.split(",")]
        conditions = [Article.categories.contains([c]) for c in cats]
        query = query.where(or_(*conditions))

    # ---- 鏃ユ湡绛涢€?----
    # ?datetime 鑼冨洿姣旇緝浠ｆ浛 cast(Date)岄伩鍏嶆椂鍖鸿浆鎹?bug
    # date_from: published_at >= 褰撳ぉ 00:00:00
    # date_to:   published_at <  娆℃棩 00:00:00堝嵆褰撳ぉ 23:59:59 浠ュ唴?    if date_from:
        dt_from = datetime.combine(date_from, time.min)
        query = query.where(Article.published_at >= dt_from)
    if date_to:
        dt_to = datetime.combine(date_to + timedelta(days=1), time.min)
        query = query.where(Article.published_at < dt_to)

    # ---- 姝ラ 3氭帓搴?----
    # 涓ょ骇鎺掑簭氱涓€绾ф寜鍙戝竷鏃ユ湡鍊掑簭堟渶板湪鍓嶏級岀浜岀骇鎸夎川閲忓垎鍊掑簭堥珮鍒嗗湪鍓嶏級
    # nullslast() 纭繚 published_at 涓虹┖鐨勬暟鎹帓鍦ㄦ渶鏈熬
    query = query.order_by(
        Article.published_at.desc().nullslast(),
        Article.quality_score.desc().nullslast(),
    )

    # ---- 姝ラ 4氭€绘暟 ----
    # ?subquery 鍖呰璁℃暟岄伩鍏嶉噸澶嶆墽琛岃繃婊ら€昏緫
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar() or 0

    # ---- 姝ラ 5氬垎椤?----
    offset = (page - 1) * size
    query = query.offset(offset).limit(size)
    result = await db.execute(query)
    # unique() 澶勭悊 joinedload 浜х敓鐨勯噸澶嶈
    articles = result.unique().scalars().all()

    # ---- 姝ラ 6氳浆鎹㈣緭鍑?----
    items = [_article_to_out(a) for a in articles]

    return ArticleListOut(
        items=items,
        total=total,
        page=page,
        size=size,
        pages=math.ceil(total / size) if total else 1,
    )


# ======================== 鍏ㄦ枃鎼滅储 ========================

@router.get("/search", response_model=ArticleListOut)
async def search_articles(
    q: str = Query(..., min_length=1, description="鎼滅储鍏抽敭璇?),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """
    鍏ㄦ枃鎼滅储 ?鏍囬鍜屾憳瑕佷腑妯＄硦鍖归厤

    浣跨敤 SQL ILIKE圥ostgreSQL 涓嶅尯鍒嗗ぇ灏忓啓鐨?LIKE夈€?    V1 涓嶆帴鍏?Elasticsearch屾暟鎹噺灏忔椂 ILIKE 瓒冲銆?    娉ㄦ剰欼LIEK 瀵瑰ぇ囨湰瀛楁鎬ц兘涓€鑸紝棰勮鏃ュ 200-500 绡囨枃绔狅紝鏆備笉闇€鍏ㄦ枃绱㈠紩銆?    """
    search_term = f"%{q}%"
    query = (
        select(Article)
        .options(joinedload(Article.source))
        .where(
            or_(
                Article.title.ilike(search_term),
                Article.summary.ilike(search_term),
            )
        )
        .where(Article.is_quality == True)  # 榛樿浠呮悳绱㈤珮璐ㄩ噺囩珷
        .order_by(
            Article.published_at.desc().nullslast(),
            Article.quality_score.desc().nullslast(),
        )
    )

    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar() or 0

    offset = (page - 1) * size
    query = query.offset(offset).limit(size)
    result = await db.execute(query)
    articles = result.unique().scalars().all()

    return ArticleListOut(
        items=[_article_to_out(a) for a in articles],
        total=total,
        page=page,
        size=size,
        pages=math.ceil(total / size) if total else 1,
    )


# ======================== 囩珷璇︽儏 ========================

@router.get("/{article_id}", response_model=ArticleOut)
async def get_article(
    article_id: str,
    db: AsyncSession = Depends(get_db),
):
    """囩珷璇︽儏 ?鎸?ID 鑾峰彇鍗曠瘒囩珷"""
    from uuid import UUID
    from fastapi import HTTPException

    query = (
        select(Article)
        .options(joinedload(Article.source))
        .where(Article.id == UUID(article_id))
    )
    result = await db.execute(query)
    a = result.unique().scalar_one_or_none()

    if not a:
        raise HTTPException(status_code=404, detail="Article not found")

    return _article_to_out(a)
