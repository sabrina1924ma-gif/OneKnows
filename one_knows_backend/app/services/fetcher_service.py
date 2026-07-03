"""
閲囬泦璋冨害鏈嶅姟 ?绠＄悊鎵€鏈?Fetcher 鐨勭敓鍛藉懆鏈?
鑱岃矗?  1. Fetcher 绫绘敞鍐岋細slug ?Fetcher 瀛愮被鐨勬槧灏勮〃
  2. 鍏ㄩ噺閲囬泦氳窇閬嶆墍鏈夊惎ㄧ殑淇℃伅婧?  3. 鍗曟簮閲囬泦氭墜鍔ㄨЕ鍙戞煇涓俊鎭簮鐨勯噰闆?
鎵╁睍瑰紡?  鍒涘缓扮殑 Fetcher 瀛愮被堝 fetchers/github.py夊悗?  鍦?Fetcher 妯″潡搴曢儴璋冪敤 register_fetcher("github", GitHubFetcher) 鍗冲彲鎺ュ叆銆?"""

import logging
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import async_session
from ..models.source import Source
from ..fetchers.base import BaseFetcher

logger = logging.getLogger(__name__)

# ======================== 鍏ㄩ噺閲囬泦 ========================

# 娉ㄥ唽琛ㄤ粠 fetchers.base 瀵煎叆堥伩鍏嶅惊鐜紩級
from ..fetchers.base import _fetcher_registry

async def run_all_fetchers():
    """
    鎵ц鎵€鏈夊惎ㄧ殑閲囬泦鍣??卞畾鏃朵换鍔?_run_fetchers 璋冪敤

    娴佺▼?      1. 鏌ヨ enabled=true 鐨勬墍鏈?Source
      2. 閬嶅巻姣忎釜 Source屾壘鍒板搴旂殑 Fetcher 绫?      3. 瀹炰緥鍖?Fetcher 骞舵墽琛?run()堥噰闆??鍘婚噸 ?鍏ュ簱?      4. 鏇存柊 Source.last_crawled_at
      5. 寮傚父闅旂氬崟涓噰闆嗗櫒宕╂簝涓嶅奖鍝嶅叾浠栭噰闆嗗櫒

    娉ㄦ剰氭墍鏈夐噰闆嗗櫒椤哄簭鎵ц堥潪骞惰夛紝鍥犱负?      - 閮ㄥ垎鐩爣缃戠珯鏈夐鐜囬檺鍒?      - 骞惰閲囬泦瀹规槗瑙﹀彂鍙嶇埇
    """
    async with async_session() as db:
        result = await db.execute(
            select(Source).where(Source.enabled == True)
        )
        sources = result.scalars().all()

        if not sources:
            logger.warning("No enabled sources found ?run 'python seed.py' to import sources.yaml")
            return

        for source in sources:
            if source.slug not in _fetcher_registry:
                logger.warning(f"鈿狅笍  No fetcher registered for source: {source.slug} ?skipping")
                continue

            try:
                fetcher_cls = _fetcher_registry[source.slug]
                fetcher = fetcher_cls(source)
                count = await fetcher.run(db)
                logger.info(f"   [{source.slug}] collected {count} new articles")

                # 鏇存柊閲囬泦鏃堕棿
                source.last_crawled_at = datetime.now(timezone.utc)
                await db.commit()

            except Exception as e:
                logger.error(f"鉂?Fetcher [{source.slug}] failed: {e}", exc_info=True)
                # 缁х画澶勭悊涓嬩竴涓噰闆嗗櫒


# ======================== 鎵嬪姩鍗曟簮閲囬泦 ========================

async def run_single_fetcher(slug: str) -> int:
    """
    鎵嬪姩杩愯鍗曚釜閲囬泦鍣??ㄤ簬璋冭瘯鎴栫鐞嗗悗鍙?
    鍙傛暟?      slug: 淇℃伅婧愭爣璇嗙屽 "github"

    杩斿洖?      板叆搴撶殑囩珷鏁伴噺
    """
    async with async_session() as db:
        result = await db.execute(select(Source).where(Source.slug == slug))
        source = result.scalar_one_or_none()
        if not source:
            raise ValueError(f"Source not found: {slug}")

        fetcher_cls = _fetcher_registry.get(slug)
        if not fetcher_cls:
            raise ValueError(f"No fetcher registered for: {slug}")

        fetcher = fetcher_cls(source)
        count = await fetcher.run(db)

        source.last_crawled_at = datetime.now(timezone.utc)
        await db.commit()

        return count
