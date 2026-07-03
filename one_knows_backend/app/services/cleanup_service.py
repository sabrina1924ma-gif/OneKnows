"""
v2 鏁版嵁娓呯悊鏈嶅姟 ?鎺у埗鏈湴瀛樺偍澧為暱

绛栫暐?  1. 姣忔棩娓呯悊氬垹闄?is_quality=False 涓旇秴杩囦繚鐣欐湡鐨勬枃绔?  2. 瀛ゅ効娓呯悊氬垹闄ら暱鏃堕棿鏈鎵撳垎鐨勬枃绔狅紙鎵撳垎绠＄嚎鍙兘宸叉斁寮冿級
  3. raw_content 娓呴櫎氬凡璇勫垎囩珷娓呯┖ raw_content堟墦鍒嗗拰鎽樿绠＄嚎鍧囦笉渚濊禆姝ゅ瓧娈碉級

璁捐鍐崇瓥?  - 淇濈暀鏈熻冻澶熼暱岀‘淇濇枃绔犳湁鍏呰冻鏃堕棿琚墦鍒?  - 娓呯悊鍓嶈褰曟棩蹇楋紝逛究鎺掓煡
  - 涓嶆竻鐞?quality_score IS NULL 鐨勬柊囩珷堝彲鑳借繕鏈疆璇㈠埌?"""

import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy import delete, update, or_
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.article import Article
from .config_service import get_config

logger = logging.getLogger(__name__)

# 榛樿淇濈暀澶╂暟 ?鍙€氳繃 SystemConfig 瑕嗙洊
DEFAULT_QUALITY_RETENTION_DAYS = 7    # 闈炰紭璐ㄦ枃绔犱繚鐣?7 澶?DEFAULT_UNSCORED_RETENTION_DAYS = 14  # 鏈墦鍒嗘枃绔犱繚鐣?14 澶╋紙缁欐墦鍒嗙绾垮厖瓒虫椂闂达級


async def cleanup_non_quality_articles(db: AsyncSession) -> dict:
    """
    娓呯悊闈炰紭璐ㄥ拰闀挎湡鏈瘎鍒嗙殑囩珷銆?
    杩斿洖娓呯悊缁熻 dict銆?    """
    # v2: 鍔ㄦ€侀厤缃繚鐣欏ぉ鏁?    quality_retention_days = await get_config(
        "CLEANUP_QUALITY_RETENTION_DAYS",
        default=DEFAULT_QUALITY_RETENTION_DAYS,
        as_type=int,
    )
    unscored_retention_days = await get_config(
        "CLEANUP_UNSCORED_RETENTION_DAYS",
        default=DEFAULT_UNSCORED_RETENTION_DAYS,
        as_type=int,
    )

    now = datetime.now(timezone.utc)
    quality_cutoff = now - timedelta(days=quality_retention_days)
    unscored_cutoff = now - timedelta(days=unscored_retention_days)

    stats = {"non_quality_deleted": 0, "unscored_deleted": 0, "raw_content_purged": 0}

    # 鈹€鈹€ 1. 鍒犻櫎宸茶瘎鍒嗙殑闈炰紭璐ㄦ枃绔?鈹€鈹€
    result = await db.execute(
        delete(Article).where(
            Article.is_quality == False,
            Article.fetched_at < quality_cutoff,
        )
    )
    stats["non_quality_deleted"] = result.rowcount

    # 鈹€鈹€ 2. 鍒犻櫎闀挎湡鏈瘎鍒嗙殑囩珷 鈹€鈹€
    result = await db.execute(
        delete(Article).where(
            Article.quality_score.is_(None),
            Article.fetched_at < unscored_cutoff,
        )
    )
    stats["unscored_deleted"] = result.rowcount

    # 鈹€鈹€ 3. 娓呯┖宸茶瘎鍒嗘枃绔犵殑 raw_content 鈹€鈹€
    result = await db.execute(
        update(Article)
        .where(
            Article.quality_score.isnot(None),
            Article.raw_content.isnot(None),
        )
        .values(raw_content=None)
    )
    stats["raw_content_purged"] = result.rowcount

    if any(stats.values()):
        await db.commit()
        logger.info(
            f"Ч Cleanup: deleted non-quality={stats['non_quality_deleted']}, "
            f"unscored={stats['unscored_deleted']}, "
            f"purged raw_content={stats['raw_content_purged']}"
        )

    return stats
