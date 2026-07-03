"""
鍒犻櫎鎵€鏈夌幇鏈夋棩鎶??杩愯鍚庢墜鍔ㄩ噸扮敓鎴?ㄦ硶: python delete_reports.py
"""
import asyncio
import sys
sys.path.insert(0, '.')

from app.database import async_session
from app.models.daily_report import DailyReport
from sqlalchemy import delete


async def main():
    async with async_session() as db:
        result = await db.execute(delete(DailyReport))
        await db.commit()
        print(f"宸插垹闄?{result.rowcount} 鏉℃棩鎶ヨ褰曘€?)


if __name__ == "__main__":
    asyncio.run(main())
