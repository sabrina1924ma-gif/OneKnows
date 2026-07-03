"""
椋炰功娑堟伅鍒嗗彂 ?灏嗘棩鎶ユ帹閫佸埌椋炰功缇よ亰

V1 浣跨敤椋炰功鑷畾涔夋満鍣ㄤ汉 Webhook堟渶绠€鍗曠殑瑰紡夛細
  - 鍦ㄩ涔︾兢鑱婅缃腑娣诲姞"鑷畾涔夋満鍣ㄤ汉"
  - 澶嶅埗 Webhook URL岄厤缃埌 .env 鐨?FEISHU_WEBHOOK_URL
  - 鏃ユ姤熸垚鍚庯紝鑷姩鎺ㄩ€佸埌璇ョ兢鑱?
椋炰功 Webhook 鏍煎紡闄愬埗?  - 鍗曟潯娑堟伅鏈€澶?20000 瀛楃
  - Markdown 鏀寔鍩烘湰鐨勬爣棰樸€佸姞绮椼€侀摼鎺?  - 涓嶆敮鎸佽〃鏍煎拰鍐呭祵 HTML

V2 璁″垝氫娇ㄩ涔﹀紑鏀惧钩鍙?API堟敮鎸佸瘜囨湰鍗＄墖銆佸缇ゅ垎鍙戙€丂鎻愰啋?"""

import json
import logging
from typing import Optional

import httpx

from ..config import settings

logger = logging.getLogger(__name__)


async def send_daily_report(
    title: str,
    content: str,
    article_count: int,
    webhook_url: Optional[str] = None,
) -> bool:
    """
    鍙戦€佹棩鎶ュ埌椋炰功缇よ亰

    鍙傛暟?      title: 鏃ユ姤鏍囬屽 "AI 璧勮鏃ユ姤 ?2026-05-24"
      content: 鏃ユ姤姝ｆ枃圡arkdown 鏍煎紡孡LM 熸垚鐨勫師濮嬪唴瀹癸級
      article_count: 囩珷鏁伴噺
      webhook_url: 椋炰功鏈哄櫒浜?Webhook URL堥粯璁や粠鐜鍙橀噺璇诲彇?
    杩斿洖?      True 琛ㄧず鍙戦€佹垚鍔燂紝False 琛ㄧず澶辫触堝け璐ユ椂璁板綍鏃ュ織浣嗕笉鎶涘紓甯革級
    """
    url = webhook_url or settings.FEISHU_WEBHOOK_URL
    if not url:
        logger.debug("FEISHU_WEBHOOK_URL not configured, skipping Feishu notification")
        return False

    # 椋炰功娑堟伅鏈夐暱搴﹂檺鍒讹紙~20000 瀛楃夛紝瓒呴暱鍐呭鎴柇
    max_length = 19000
    if len(content) > max_length:
        content = content[:max_length] + "\n\n︼紙鍐呭杩囬暱屽凡鎴柇岃鐧诲綍鍚庡彴鏌ョ湅瀹屾暣鏃ユ姤?

    # 浣跨敤椋炰功"瀵屾枃鏈?娑堟伅鍗＄墖鏍煎紡
    payload = {
        "msg_type": "interactive",
        "card": {
            "header": {
                "title": {
                    "content": title,
                    "tag": "plain_text",
                },
                "template": "blue",
            },
            "elements": [
                {
                    "tag": "markdown",
                    "content": content,
                },
                {
                    "tag": "hr",
                },
                {
                    "tag": "note",
                    "elements": [
                        {
                            "tag": "plain_text",
                            "content": (
                                f"搳 鏈棩鍏辨敹褰?{article_count} 绡囬珮璐ㄩ噺 AI 璧勮\n"
                                f"晲 ?OneKnows 鑷姩熸垚岃鎯呰绠＄悊鍚庡彴"
                            ),
                        }
                    ],
                },
            ],
        },
    }

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                url,
                json=payload,
                headers={"Content-Type": "application/json"},
            )
            result = resp.json()

            # 椋炰功 Webhook 杩斿洖鏍煎紡歿"code": 0, "msg": "success"} 琛ㄧず鎴愬姛
            if resp.status_code == 200 and result.get("code") == 0:
                logger.info(f"鉁?Feishu report sent: {title} ({article_count} articles)")
                return True
            else:
                logger.error(
                    f"鉂?Feishu report send failed: status={resp.status_code}, "
                    f"code={result.get('code')}, msg={result.get('msg')}"
                )
                return False

    except httpx.TimeoutException:
        logger.error("鉂?Feishu webhook timeout after 15s")
        return False
    except Exception as e:
        logger.error(f"鉂?Feishu webhook error: {type(e).__name__}: {e}")
        return False
