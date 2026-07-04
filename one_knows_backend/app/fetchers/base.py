import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from ..models.article import Article
from ..models.source import Source
from ..services.dedup_service import is_duplicate, url_hash

logger = logging.getLogger(__name__)

_fetcher_registry: dict[str, type["BaseFetcher"]] = {}


@dataclass
class RawArticle:
    title: str
    url: str
    author: Optional[str] = None
    summary: Optional[str] = None
    raw_content: Optional[str] = None
    published_at: Optional[datetime] = None
    metadata: dict = field(default_factory=dict)


def register_fetcher(source_type: str):
    def decorator(cls: type["BaseFetcher"]):
        _fetcher_registry[source_type] = cls
        return cls

    return decorator


class BaseFetcher(ABC):
    def __init__(self, source: Source):
        self.source = source
        self.config = source.config or {}

    @abstractmethod
    async def fetch(self) -> list[RawArticle]:
        raise NotImplementedError

    async def run(self, db: AsyncSession) -> int:
        saved = 0
        for raw in await self.fetch():
            if await is_duplicate(db, raw.url):
                continue
            db.add(
                Article(
                    source_id=self.source.id,
                    title=raw.title,
                    url=raw.url,
                    url_hash=url_hash(raw.url),
                    author=raw.author,
                    summary=raw.summary,
                    raw_content=raw.raw_content,
                    published_at=raw.published_at or datetime.now(timezone.utc),
                )
            )
            saved += 1
        logger.info("Fetcher %s saved %s articles", self.source.slug, saved)
        return saved
