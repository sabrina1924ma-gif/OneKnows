import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, JSON, Numeric, String, Text, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..database import Base


class Article(Base):
    __tablename__ = "articles"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    source_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid,
        ForeignKey("sources.id", ondelete="SET NULL"),
        nullable=True,
    )
    source: Mapped["Source | None"] = relationship("Source", lazy="joined")

    title: Mapped[str] = mapped_column(Text, nullable=False)
    url: Mapped[str] = mapped_column(Text, nullable=False)
    url_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    author: Mapped[str | None] = mapped_column(String(200))
    summary: Mapped[str | None] = mapped_column(Text)
    summary_cn: Mapped[str | None] = mapped_column(Text)
    raw_content: Mapped[str | None] = mapped_column(Text)

    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    fetched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    quality_score: Mapped[float | None] = mapped_column(Numeric(5, 2))
    is_quality: Mapped[bool] = mapped_column(Boolean, default=False)
    keywords: Mapped[list] = mapped_column(JSON, default=list)
    categories: Mapped[list] = mapped_column(JSON, default=list)

    quality_detail: Mapped["QualityScore | None"] = relationship(
        "QualityScore",
        back_populates="article",
        uselist=False,
        lazy="joined",
    )

    __table_args__ = (
        Index("idx_articles_published", "published_at"),
        Index("idx_articles_source", "source_id"),
        Index("idx_articles_quality", "is_quality", "published_at"),
        Index("idx_articles_keywords", "keywords", postgresql_using="gin"),
        Index("idx_articles_categories", "categories", postgresql_using="gin"),
    )


class QualityScore(Base):
    __tablename__ = "quality_scores"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    article_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("articles.id", ondelete="CASCADE"),
        unique=True,
    )
    timeliness: Mapped[int] = mapped_column(Integer, nullable=False)
    timeliness_reason: Mapped[str | None] = mapped_column(String(200))
    density: Mapped[int] = mapped_column(Integer, nullable=False)
    density_reason: Mapped[str | None] = mapped_column(String(200))
    usefulness: Mapped[int] = mapped_column(Integer, nullable=False)
    usefulness_reason: Mapped[str | None] = mapped_column(String(200))
    novelty: Mapped[int] = mapped_column(Integer, nullable=False)
    novelty_reason: Mapped[str | None] = mapped_column(String(200))
    total_score: Mapped[int] = mapped_column(Integer, nullable=False)
    keywords: Mapped[list] = mapped_column(JSON, default=list)
    categories: Mapped[list] = mapped_column(JSON, default=list)
    llm_response: Mapped[str | None] = mapped_column(Text)
    scored_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    article: Mapped["Article"] = relationship("Article", back_populates="quality_detail")
