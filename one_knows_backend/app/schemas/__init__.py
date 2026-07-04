from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class QualityScoreOut(BaseModel):
    timeliness: int
    timeliness_reason: Optional[str] = None
    density: int
    density_reason: Optional[str] = None
    usefulness: int
    usefulness_reason: Optional[str] = None
    novelty: int
    novelty_reason: Optional[str] = None
    total_score: int
    keywords: list[str] = Field(default_factory=list)
    categories: list[str] = Field(default_factory=list)

    model_config = {"from_attributes": True}


class ArticleOut(BaseModel):
    id: UUID
    source_id: Optional[UUID] = None
    source_name: Optional[str] = None
    source_slug: Optional[str] = None
    title: str
    url: str
    author: Optional[str] = None
    summary: Optional[str] = None
    summary_cn: Optional[str] = None
    published_at: Optional[datetime] = None
    quality_score: Optional[float] = None
    is_quality: bool = False
    keywords: list[str] = Field(default_factory=list)
    categories: list[str] = Field(default_factory=list)
    quality_detail: Optional[QualityScoreOut] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ArticleListOut(BaseModel):
    items: list[ArticleOut]
    total: int
    page: int
    size: int
    pages: int


class SourceOut(BaseModel):
    id: UUID
    name: str
    slug: str
    type: str
    url: str
    enabled: bool
    crawl_interval: int
    last_crawled_at: Optional[datetime] = None
    article_count: Optional[int] = None

    model_config = {"from_attributes": True}


class SourceUpdate(BaseModel):
    enabled: Optional[bool] = None
    crawl_interval: Optional[int] = None


class DailyReportOut(BaseModel):
    id: UUID
    report_date: str
    title: str
    content: str
    article_count: int
    generated_at: datetime

    model_config = {"from_attributes": True}


class BookmarkOut(BaseModel):
    id: UUID
    article: ArticleOut
    created_at: datetime

    model_config = {"from_attributes": True}


class StatsOut(BaseModel):
    total_articles: int
    quality_articles: int
    sources_count: int
    today_articles: int
    category_distribution: dict[str, int]
    source_distribution: dict[str, int]


class KeywordTrendOut(BaseModel):
    keyword: str
    article_count_7d: int
    article_count_30d: int
    trend: str


class CategoryInfo(BaseModel):
    slug: str
    name: str
    description: str
    article_count: int = 0
