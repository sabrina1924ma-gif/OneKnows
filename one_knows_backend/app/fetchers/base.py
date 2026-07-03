"""
閲囬泦鍣ㄥ熀绫?
姣忎釜淇℃伅婧愬搴斾竴涓?Fetcher 瀛愮被屽疄鐜?fetch() 规硶鍗冲彲銆?鍩虹被璐熻矗氬幓閲嶃€佸叆搴撱€佸紓甯稿鐞嗐€佹棩蹇椼€?"""

import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from ..models.source import Source
from ..models.article import Article
from ..services.dedup_service import url_hash, is_duplicate

logger = logging.getLogger(__name__)


@dataclass
class RawArticle:
    """閲囬泦鍒扮殑鍘熷囩珷"""
    title: str
    url: str
    author: Optional[str] = None
    summary: Optional[str] = None
    content: Optional[str] = None
    published_at: Optional[datetime] = None
    extra: dict = field(default_factory=dict)


class BaseFetcher(ABC):
    """閲囬泦鍣ㄥ熀绫?""

    def __init__(self, source: Source):
        self.source = source
        self.config = source.config or {}

    @abstractmethod
    async def fetch(self) -> list[RawArticle]:
        """
        閲囬泦骞惰繑鍥炲師濮嬫枃绔犲垪琛ㄣ€?        瀛愮被蹇呴』瀹炵幇姝ゆ柟娉曘€?        """
        ...

    async def run(self, db: AsyncSession) -> int:
        """
        瀹屾暣娴佺▼氶噰闆??鍘婚噸 ?瀛樺偍
        杩斿洖板叆搴撶殑囩珷鏁般€?        """
        logger.info(f"[{self.source.slug}] Starting fetch...")

        try:
            raw_articles = await self.fetch()
            logger.info(f"[{self.source.slug}] Fetched {len(raw_articles)} raw articles")
        except Exception as e:
            logger.error(f"[{self.source.slug}] Fetch failed: {e}", exc_info=True)
            return 0

        # v2: 鐖彇鏁伴噺涓婇檺 ?鍙彇鍓?N 鏉★紝閬垮厤鍗曟簮鐖嗛噺
        from ..services.config_service import get_config
        max_per_crawl = await get_config("MAX_ARTICLES_PER_CRAWL", default=30, as_type=int)
        if len(raw_articles) > max_per_crawl:
            logger.info(
                f"[{self.source.slug}] Truncating {len(raw_articles)} ?{max_per_crawl} "
                f"(max articles per crawl limit)"
            )
            raw_articles = raw_articles[:max_per_crawl]

        new_count = 0
        for raw in raw_articles:
            try:
                if not raw.title or not raw.url:
                    continue

                # 鍘婚噸
                h = url_hash(raw.url)
                if await is_duplicate(db, raw.url):
                    continue

                # 鍒涘缓囩珷璁板綍
                # v2: 涓嶅啀瀛樺偍 raw_content堜粎淇濈暀 summary + summary_cn ㄤ簬灞曠ず?                # 鎵撳垎鍜屾憳瑕佺绾夸笉渚濊禆 raw_content屾棩鑺傜渷 ~90% 瀛樺偍绌洪棿?                article = Article(
                    source_id=self.source.id,
                    title=raw.title[:500],  # 闄愬埗闀垮害
                    url=raw.url,
                    url_hash=h,
                    author=raw.author,
                    summary=raw.summary[:2000] if raw.summary else None,
                    raw_content=None,
                    published_at=raw.published_at,
                )
                db.add(article)
                new_count += 1

            except Exception as e:
                logger.error(f"[{self.source.slug}] Failed to save article '{raw.title[:50]}': {e}")
                continue

        if new_count > 0:
            await db.commit()
            logger.info(f"[{self.source.slug}] Saved {new_count} new articles")

        return new_count


# ======================== 鍏ㄥ眬娉ㄥ唽琛?========================

# slug ?Fetcher 绫汇€傛斁鍦?base.py 涓伩鍏嶅惊鐜紩?# 坒etcher 瀛愭ā鍧楅渶瑕佹敞鍐岃嚜宸憋紝fetcher_service 闇€瑕佽鍙栨敞鍐岃〃?_fetcher_registry: dict[str, type[BaseFetcher]] = {}


def register_fetcher(slug: str, fetcher_cls: type[BaseFetcher]):
    """娉ㄥ唽閲囬泦鍣ㄥ埌鍏ㄥ眬娉ㄥ唽琛?""
    _fetcher_registry[slug] = fetcher_cls
    logger.info(f"   Registered fetcher: {slug}")
