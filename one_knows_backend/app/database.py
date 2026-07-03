"""
鏁版嵁搴??SQLAlchemy 2.0 寮傛寮曟搸 + Session 绠＄悊

鏀寔鍙屾ā寮忥細
  1. PostgreSQL堢敓浜?闃块噷浜戯級氳缃?DATABASE_URL
  2. SQLite堟湰鍦板紑鍙戯級氳缃?USE_SQLITE=true岄浂渚濊禆鍚姩

鍏抽敭璁捐?  - engine 鍜?async_session 鏄ā鍧楃骇鍗曚緥屾暣涓簲ㄥ叡浜?  - get_db() ㄤ簬 FastAPI 渚濊禆娉ㄥ叆岃嚜鍔ㄧ鐞嗕細璇濈敓鍛藉懆鏈?  - init_db() 鍦ㄥ簲ㄥ惎鍔ㄦ椂鑷姩寤鸿〃堝紑鍙戠幆澧冿級
  - SQLite 妯″紡涓?pool_size 绛夊弬鏁颁笉閫傜敤岃嚜鍔ㄨ烦杩?"""

import os
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from .config import settings


# ======================== 寮曟搸閰嶇疆 ========================

def _build_engine():
    """鏍规嵁閰嶇疆鏋勫缓鏁版嵁搴撳紩鎿?""
    if settings.USE_SQLITE:
        # ---- SQLite 鏈湴寮€鍙戞ā寮?----
        # aiosqlite 鏄?SQLite 鐨勫紓姝ラ┍鍔?        db_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),  # backend/ 鐩綍
            settings.SQLITE_PATH,
        )
        sqlite_url = f"sqlite+aiosqlite:///{db_path}"
        return create_async_engine(
            sqlite_url,
            echo=settings.DEBUG,
            # SQLite 涓嶆敮鎸佽繛鎺ユ睜屽崟杩炴帴鍗冲彲
        )
    else:
        # ---- PostgreSQL 熶骇妯″紡 ----
        return create_async_engine(
            settings.DATABASE_URL,
            echo=settings.DEBUG,
            pool_size=10,       # 杩炴帴姹犲ぇ灏?            max_overflow=20,    # 婧㈠嚭杩炴帴鏁?        )


engine = _build_engine()

# Session 宸ュ巶 ?姣忔璋冪敤 async_session() 鍒涘缓涓€涓柊鐨勬暟鎹簱浼氳瘽
async_session = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,  # 鎻愪氦鍚庝笉浣垮璞¤繃鏈燂紝逛究鍚庣画璁块棶
)


# ======================== ORM 鍩虹被 ========================

class Base(DeclarativeBase):
    """鎵€鏈?ORM 妯″瀷鐨勫熀绫??缁ф壙鑷?SQLAlchemy DeclarativeBase"""
    pass


# ======================== 渚濊禆娉ㄥ叆 ========================

async def get_db() -> AsyncSession:
    """
    FastAPI 渚濊禆娉ㄥ叆氫负姣忎釜璇锋眰鍒涘缓鐙珛鐨勬暟鎹簱浼氳瘽

    ㄦ硶?        @router.get("/articles")
        async def list_articles(db: AsyncSession = Depends(get_db)):
            ...

    浼氳瘽鍦ㄨ姹傚鐞嗗畬鎴愬悗鑷姩鍏抽棴屾棤璁烘垚鍔熻繕鏄紓甯搞€?    """
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()


# ======================== 鍒濆鍖?========================

async def init_db():
    """
    鍒涘缓鎵€鏈夋暟鎹簱琛紙濡傛灉涓嶅瓨鍦級屽苟琛ュ叏鍙兘缂哄け鐨勫垪銆?
    鍦ㄥ簲ㄥ惎鍔ㄦ椂璋冪敤涓€娆°€?    - CREATE TABLE IF NOT EXISTS氶娆″惎鍔ㄥ缓琛?    - ALTER TABLE ADD COLUMN氬凡鏈夋暟鎹簱娣诲姞板瀛楁堝拷鐣ュ凡瀛樺湪鐨勫垪?    """
    from sqlalchemy import text

    async with engine.begin() as conn:
        # 寤鸿〃
        await conn.run_sync(Base.metadata.create_all)

        # 琛ュ叏宸叉湁琛ㄤ腑鍙兘缂哄け鐨勫垪堟ā鍨嬫洿板悗?        # articles 琛?        for col_sql in [
            "ALTER TABLE articles ADD COLUMN summary_cn TEXT",
        ]:
            try:
                await conn.execute(text(col_sql))
            except Exception:
                pass  # 鍒楀凡瀛樺湪屽拷鐣?
        # quality_scores 琛??v2 璇勫垎鍘熷洜瀛楁
        for col_sql in [
            "ALTER TABLE quality_scores ADD COLUMN timeliness_reason VARCHAR(200)",
            "ALTER TABLE quality_scores ADD COLUMN density_reason VARCHAR(200)",
            "ALTER TABLE quality_scores ADD COLUMN usefulness_reason VARCHAR(200)",
            "ALTER TABLE quality_scores ADD COLUMN novelty_reason VARCHAR(200)",
        ]:
            try:
                await conn.execute(text(col_sql))
            except Exception:
                pass  # 鍒楀凡瀛樺湪屽拷鐣?