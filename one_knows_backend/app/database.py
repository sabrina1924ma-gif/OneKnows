import os
from collections.abc import AsyncGenerator

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from .config import settings


def _build_engine():
    if settings.USE_SQLITE:
        db_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            settings.SQLITE_PATH,
        )
        return create_async_engine(
            f"sqlite+aiosqlite:///{db_path}",
            echo=settings.DEBUG,
        )

    return create_async_engine(
        settings.DATABASE_URL,
        echo=settings.DEBUG,
        pool_size=10,
        max_overflow=20,
    )


engine = _build_engine()
async_session = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    pass


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session() as session:
        yield session


async def init_db() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

        for col_sql in [
            "ALTER TABLE articles ADD COLUMN summary_cn TEXT",
            "ALTER TABLE quality_scores ADD COLUMN timeliness_reason VARCHAR(200)",
            "ALTER TABLE quality_scores ADD COLUMN density_reason VARCHAR(200)",
            "ALTER TABLE quality_scores ADD COLUMN usefulness_reason VARCHAR(200)",
            "ALTER TABLE quality_scores ADD COLUMN novelty_reason VARCHAR(200)",
        ]:
            try:
                await conn.execute(text(col_sql))
            except Exception:
                pass
