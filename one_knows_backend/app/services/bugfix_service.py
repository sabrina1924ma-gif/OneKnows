from sqlalchemy.ext.asyncio import AsyncSession

from ..database import async_session
from ..models.bug_fix import BugFix


async def record_bug_fix(
    title: str,
    description: str = "",
    root_cause: str = "",
    fix_summary: str = "",
    files_changed: list[str] | None = None,
    tests_run: list[str] | None = None,
    db: AsyncSession | None = None,
) -> BugFix:
    async def _create(session: AsyncSession) -> BugFix:
        item = BugFix(
            title=title,
            description=description,
            root_cause=root_cause,
            fix_summary=fix_summary,
            files_changed=files_changed or [],
            tests_run=tests_run or [],
            status="resolved",
        )
        session.add(item)
        await session.commit()
        await session.refresh(item)
        return item

    if db is not None:
        return await _create(db)

    async with async_session() as session:
        return await _create(session)
