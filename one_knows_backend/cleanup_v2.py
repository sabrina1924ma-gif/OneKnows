"""
v2 娓呯悊鑴氭湰 ?杩愯涓€娆″嵆鍙?1. 鍒犻櫎 5 涓棫閲囬泦鍣ㄦ枃浠?2. 绂佺敤鏁版嵁搴撲腑鏃т俊鎭簮 + 娣诲姞 Observer
3. 娓呴櫎鏃т俊鎭簮鐨勫巻鍙叉枃绔狅紙鍙€夛級

杩愯瑰紡:  cd one_knows_backend && python cleanup_v2.py
"""

import os
import sys
import asyncio

sys.path.insert(0, os.path.dirname(__file__))

# 鈹€鈹€ 1. 鍒犻櫎鏃ч噰闆嗗櫒囦欢 鈹€鈹€
OLD_FILES = [
    "app/fetchers/huggingface.py",
    "app/fetchers/rss_blogs.py",
    "app/fetchers/juejin.py",
    "app/fetchers/csdn.py",
    "app/fetchers/oschina.py",
]

print("=" * 50)
print("OneKnows v2 ?Cleanup")
print("=" * 50)

print("\n棏  Step 1: Deleting old fetcher files...")
for f in OLD_FILES:
    path = os.path.join(os.path.dirname(__file__), f)
    if os.path.exists(path):
        os.remove(path)
        print(f"   鉁?Deleted: {f}")
    else:
        print(f"   鈴? Already gone: {f}")


# 鈹€鈹€ 2. 鏁版嵁搴撴搷浣?鈹€鈹€
async def db_cleanup():
    from sqlalchemy import select, update, delete
    from app.database import async_session, init_db
    from app.models.source import Source
    from app.models.article import Article

    await init_db()

    OLD_SLUGS = {"huggingface", "rss-blogs", "juejin", "csdn", "oschina"}
    NEW_SLUG = "observer"

    async with async_session() as db:
        print("\n摝 Step 2: Disabling old sources in database...")
        result = await db.execute(select(Source))
        sources = result.scalars().all()

        for s in sources:
            if s.slug in OLD_SLUGS:
                s.enabled = False
                print(f"   毇 Disabled: {s.slug} ({s.name})")

        # 妫€鏌?observer 鏄惁瀛樺湪
        existing = await db.execute(select(Source).where(Source.slug == NEW_SLUG))
        if not existing.scalar_one_or_none():
            print(f"\n   鈿狅笍  Observer not found in DB. Run 'python seed.py' to add it.")
        else:
            print(f"   鉁?Observer already exists in DB")

        await db.commit()

        # 鈹€鈹€ 3. 鍒犻櫎鏃т俊鎭簮鐨勫巻鍙叉枃绔?鈹€鈹€
        print("\nЧ Step 3: Deleting articles from old sources...")
        for s in sources:
            if s.slug in OLD_SLUGS:
                result = await db.execute(
                    delete(Article).where(Article.source_id == s.id)
                )
                count = result.rowcount
                print(f"   棏  Deleted {count} articles from {s.name}")
        await db.commit()

    print("\n鉁?Cleanup complete! Restart the backend now.")

asyncio.run(db_cleanup())
