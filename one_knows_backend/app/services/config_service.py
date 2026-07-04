import logging
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import async_session
from ..models.system_config import SystemConfig

logger = logging.getLogger(__name__)

_config_cache: dict[str, str] = {}


async def refresh_cache() -> None:
    global _config_cache
    try:
        async with async_session() as db:
            result = await db.execute(select(SystemConfig))
            _config_cache = {
                row.key: row.value
                for row in result.scalars().all()
                if row.value is not None
            }
    except Exception as exc:
        logger.warning("Failed to refresh config cache: %s", exc)


async def get_config(key: str, default: Any = None, as_type: type = str) -> Any:
    if key not in _config_cache:
        await refresh_cache()

    value = _config_cache.get(key)
    if value is None:
        return default

    try:
        if as_type is bool:
            return value.lower() in {"true", "1", "yes", "on"}
        return as_type(value)
    except (TypeError, ValueError):
        logger.warning("Config %s=%r cannot be cast to %s", key, value, as_type.__name__)
        return default


async def set_config(db: AsyncSession, key: str, value: str, description: str = "") -> None:
    result = await db.execute(select(SystemConfig).where(SystemConfig.key == key))
    item = result.scalar_one_or_none()
    if item:
        item.value = value
        if description:
            item.description = description
    else:
        db.add(SystemConfig(key=key, value=value, description=description))
    await db.commit()
    _config_cache[key] = value


async def get_all_configs(db: AsyncSession) -> dict[str, str]:
    result = await db.execute(select(SystemConfig))
    return {
        row.key: row.value
        for row in result.scalars().all()
        if row.value is not None
    }
