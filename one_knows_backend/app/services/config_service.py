"""
v2 閰嶇疆鏈嶅姟 ?杩愯鏃跺姩鎬侀厤缃殑璇诲彇涓庡啓鍏?
璁捐鍘熷垯?  - 璇讳紭鍏堢骇欴B (SystemConfig) > .env / config.py 榛樿鍊?  - 鍐欙細閫氳繃绠＄悊鍚庡彴鍐欏叆 SystemConfig 琛紝鍗虫椂熸晥
  - 缂撳瓨氱畝鍗曞唴瀛樼紦瀛橈紝姣忔浠?DB 鍒锋柊鏃舵洿?
浣跨敤瑰紡?  from .config_service import get_config
  threshold = await get_config("QUALITY_THRESHOLD", default=20, as_type=int)
"""

import logging
from typing import Any, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import async_session
from ..models.system_config import SystemConfig

logger = logging.getLogger(__name__)

# 绠€鍗曞唴瀛樼紦瀛橈細key ?(value, ...)
_config_cache: dict[str, str] = {}


async def refresh_cache() -> None:
    """浠庢暟鎹簱閲嶆柊鍔犺浇鎵€鏈夐厤缃埌鍐呭瓨缂撳瓨"""
    global _config_cache
    try:
        async with async_session() as db:
            result = await db.execute(select(SystemConfig))
            rows = result.scalars().all()
            _config_cache = {row.key: row.value for row in rows if row.value is not None}
    except Exception as e:
        logger.warning(f"Failed to refresh config cache: {e}")


async def get_config(
    key: str,
    default: Any = None,
    as_type: type = str,
) -> Any:
    """
    鑾峰彇閰嶇疆鍊硷紙DB 浼樺厛宒efault 鍏滃簳夈€?
    鍙傛暟?      key: 閰嶇疆閿悕
      default: 榛樿鍊硷紙DB 涓笉瀛樺湪鏃惰繑鍥烇級
      as_type: 鏈熸湜鐨勭被鍨嬶紙str / int / float / bool?    """
    if key not in _config_cache:
        await refresh_cache()

    value = _config_cache.get(key)
    if value is None:
        return default

    try:
        if as_type == bool:
            return value.lower() in ("true", "1", "yes")
        return as_type(value)
    except (ValueError, TypeError):
        logger.warning(f"Config {key}={value!r} cannot be cast to {as_type.__name__}, using default {default!r}")
        return default


async def set_config(db: AsyncSession, key: str, value: str, description: str = "") -> None:
    """
    璁剧疆閰嶇疆鍊硷紙鍐欏叆 DB 骞跺埛扮紦瀛橈級銆?
    鍙傛暟?      db: 鏁版嵁搴撲細璇?      key: 閰嶇疆閿悕
      value: 閰嶇疆鍊硷紙瀛楃涓叉牸寮忥級
      description: 璇存槑囧瓧
    """
    result = await db.execute(
        select(SystemConfig).where(SystemConfig.key == key)
    )
    existing = result.scalar_one_or_none()

    if existing:
        existing.value = value
        if description:
            existing.description = description
    else:
        db.add(SystemConfig(key=key, value=value, description=description))

    await db.commit()
    _config_cache[key] = value
    logger.info(f"Config set: {key} = {value}")


async def get_all_configs(db: AsyncSession) -> dict[str, str]:
    """鑾峰彇鎵€鏈夐厤缃紙绠＄悊鍚庡彴級"""
    result = await db.execute(select(SystemConfig))
    return {row.key: row.value for row in result.scalars().all() if row.value is not None}
