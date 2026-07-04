import logging
from typing import Optional

import httpx

from ..config import settings

logger = logging.getLogger(__name__)


async def send_daily_report(title: str, content: str, article_count: int) -> bool:
    if not settings.FEISHU_WEBHOOK_URL:
        logger.info("FEISHU_WEBHOOK_URL is not configured")
        return False

    payload = {
        "msg_type": "text",
        "content": {"text": f"{title}\n\nArticles: {article_count}\n\n{content[:3000]}"},
    }
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.post(settings.FEISHU_WEBHOOK_URL, json=payload)
        response.raise_for_status()
    return True


async def send_text_message(text: str, webhook_url: Optional[str] = None) -> bool:
    url = webhook_url or settings.FEISHU_WEBHOOK_URL
    if not url:
        return False
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.post(url, json={"msg_type": "text", "content": {"text": text}})
        response.raise_for_status()
    return True
