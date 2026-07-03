
"""
鏁版嵁搴撳垵濮嬪寲鑴氭湰 ?棣栨閮ㄧ讲鏃惰繍琛屼竴娆?
鍔熻兘?  1. 鍒涘缓鎵€鏈夋暟鎹簱琛紙閫氳繃 init_db?  2. 瀵煎叆 sources.yaml 涓殑淇℃伅婧愰厤缃埌 sources 琛?  3. 鍒涘缓榛樿ㄦ埛圴1 纭紪鐮?ID屾棤闇€娉ㄥ唽/鐧诲綍?
浣跨敤规硶?  cd backend/
  python seed.py

  鎴栬€呰 Docker 瀹瑰櫒鍦ㄥ惎鍔ㄦ椂鑷姩鎵ц堣 Dockerfile夈€?  骞傜瓑鎬э細閲嶅杩愯涓嶄細閲嶅鍒涘缓宸插瓨鍦ㄧ殑璁板綍銆?"""

import asyncio
import yaml
import sys
import os

# 灏?backend/ 鍔犲叆 Python 璺緞
sys.path.insert(0, os.path.dirname(__file__))

from sqlalchemy import select
from app.database import async_session, init_db
from app.models.source import Source


async def seed_sources(yaml_path: str = "sources.yaml"):
    """
    浠?sources.yaml 瀵煎叆淇℃伅婧愰厤缃埌鏁版嵁搴?
    骞傜瓑鎬э細閫氳繃 slug 鍒ゆ柇鏄惁宸插瓨鍦紝宸插瓨鍦ㄧ殑鑷姩璺宠繃銆?
    閰嶇疆囦欢瀛楁璇存槑堝弬瑙?sources.yaml夛細
      slug:     鍞竴鏍囪瘑堝 "github"夛紝ㄤ簬 API 绛涢€夊拰 Fetcher 鏄犲皠
      name:     鏄剧ず鍚嶇О堝 "GitHub Trending"?      type:     閲囬泦绫诲瀷坅pi / rss / html / browser?      url:      閲囬泦鐩爣鐨勫熀纭€ URL
      config:   閲囬泦鍣ㄨ嚜瀹氫箟鍙傛暟圝SON 瀵硅薄屼笉鍚岄噰闆嗗櫒鐨勬剰涔変笉鍚岋級
      enabled:  鏄惁鍚敤
      crawl_interval: 閲囬泦闂撮殧堢?    """
    with open(yaml_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    async with async_session() as db:
        # 鍏堢‘淇濊〃瀛樺湪
        await init_db()

        for src_data in data["sources"]:
            # 妫€鏌ユ槸鍚﹀凡瀛樺湪
            existing_result = await db.execute(
                select(Source).where(Source.slug == src_data["slug"])
            )
            existing = existing_result.scalar_one_or_none()

            if existing:
                # v2: 宸插瓨鍦ㄥ垯瀹屾暣鏇存柊坰ources.yaml 涓烘潈濞侀厤缃簮?                existing.name = src_data.get("name", existing.name)
                existing.type = src_data.get("type", existing.type)
                existing.url = src_data.get("url", existing.url)
                existing.config = src_data.get("config", {})
                existing.enabled = src_data.get("enabled", True)
                existing.crawl_interval = src_data.get("crawl_interval", 1800)
                print(f"  攧 [UPDATE] {src_data['slug']} ?full refresh from sources.yaml")
            else:
                source = Source(
                    name=src_data["name"],
                    slug=src_data["slug"],
                    type=src_data["type"],
                    url=src_data["url"],
                    config=src_data.get("config", {}),
                    enabled=src_data.get("enabled", True),
                    crawl_interval=src_data.get("crawl_interval", 1800),
                )
                db.add(source)
                print(f"  鉁?[OK] {src_data['slug']} ({src_data['name']})")

        await db.commit()
        print(f"\n摝 Sources seeded: {len(data['sources'])} total")


async def seed_default_user():
    """
    鍒涘缓 V1 榛樿ㄦ埛

    涓轰粈涔?V1 闇€瑕佸浐瀹氱敤鎴?ID?      - 鏀惰棌鍔熻兘闇€瑕?user_id 澶栭敭
      - V1 涓嶅仛璁よ瘉屾墍鏈夋搷浣滅粦瀹氬埌鍚屼竴ㄦ埛
      - 鍥哄畾 ID "00000000-0000-0000-0000-000000000001" 逛究鍓嶅悗绔‖缂栫爜
      - V2 鎺ュ叆 JWT 璁よ瘉鍚庯紝姝ら粯璁ょ敤鎴峰彲淇濈暀鎴栧垹闄?    """
    import uuid
    from app.models.user import User

    async with async_session() as db:
        existing = await db.execute(
            select(User).where(User.username == "admin")
        )
        if existing.scalar_one_or_none():
            print("  鈴? Default user already exists")
            return

        user = User(
            id=uuid.UUID("00000000-0000-0000-0000-000000000001"),
            username="admin",
            email="admin@one-knows.dev",
            password_hash="changeme",  # V1 涓嶅疄鐜拌璇侊紝浠呭崰浣?        )
        db.add(user)
        await db.commit()
        print("  鉁?Default user created (id: 00000000-0000-0000-0000-000000000001)")


async def main():
    """
    涓绘祦绋嬶細椤哄簭鎵ц鎵€鏈夊垵濮嬪寲姝ラ

    姝ラ涔嬮棿鏃犱緷璧栧叧绯伙紝浣嗘寜閫昏緫椤哄簭鎵ц浠ヤ究瑙傚療鏃ュ織銆?    """
    print("=" * 50)
    print("OneKnows ?Database Seeder")
    print("=" * 50)

    print("\n摝 Step 1: Seeding sources from sources.yaml...")
    await seed_sources()

    print("\n懁 Step 2: Creating default user...")
    await seed_default_user()

    print("\n鉁?Seed complete!")


if __name__ == "__main__":
    asyncio.run(main())