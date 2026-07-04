import asyncio
import os
import sys
import uuid
from pathlib import Path

import yaml
from sqlalchemy import select

sys.path.insert(0, os.path.dirname(__file__))

from app.database import async_session, init_db  # noqa: E402
from app.models.source import Source  # noqa: E402
from app.models.user import User  # noqa: E402

DEFAULT_USER_ID = uuid.UUID("00000000-0000-0000-0000-000000000001")


async def seed_sources(yaml_path: str = "sources.yaml") -> int:
    path = Path(__file__).resolve().parent / yaml_path
    if not path.exists():
        print(f"Source file not found: {path}")
        return 0

    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    sources = data.get("sources", [])

    async with async_session() as db:
        for item in sources:
            result = await db.execute(select(Source).where(Source.slug == item["slug"]))
            source = result.scalar_one_or_none()
            if source:
                source.name = item.get("name", source.name)
                source.type = item.get("type", source.type)
                source.url = item.get("url", source.url)
                source.config = item.get("config", {})
                source.enabled = item.get("enabled", True)
                source.crawl_interval = item.get("crawl_interval", 1800)
            else:
                db.add(
                    Source(
                        name=item["name"],
                        slug=item["slug"],
                        type=item["type"],
                        url=item["url"],
                        config=item.get("config", {}),
                        enabled=item.get("enabled", True),
                        crawl_interval=item.get("crawl_interval", 1800),
                    )
                )
        await db.commit()
    return len(sources)


async def seed_default_user() -> bool:
    async with async_session() as db:
        result = await db.execute(select(User).where(User.id == DEFAULT_USER_ID))
        if result.scalar_one_or_none():
            return False
        db.add(
            User(
                id=DEFAULT_USER_ID,
                username="admin",
                email="admin@one-knows.dev",
                password_hash="changeme",
            )
        )
        await db.commit()
    return True


async def main() -> None:
    await init_db()
    source_count = await seed_sources()
    created_user = await seed_default_user()
    print(f"Seeded {source_count} sources.")
    print("Default user created." if created_user else "Default user already exists.")


if __name__ == "__main__":
    asyncio.run(main())
