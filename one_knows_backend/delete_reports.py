import asyncio
import os
import sys

from sqlalchemy import delete

sys.path.insert(0, os.path.dirname(__file__))

from app.database import async_session  # noqa: E402
from app.models.daily_report import DailyReport  # noqa: E402


async def main() -> None:
    async with async_session() as db:
        result = await db.execute(delete(DailyReport))
        await db.commit()
        print(f"Deleted {result.rowcount or 0} daily report records.")


if __name__ == "__main__":
    asyncio.run(main())
