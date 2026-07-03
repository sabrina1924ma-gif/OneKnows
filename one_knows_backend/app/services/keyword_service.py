"""
鐙珛鍏抽敭璇嶆彁鍙栫绾??涓庤瘎鍒嗘祦绋嬪畬鍏ㄨВ鑰?
璁捐鐩爣?  1. 杞婚噺绾?LLM 璋冪敤屽彧鍋氬叧閿瘝鎻愬彇屼笉鍋氳瘎鍒?  2. 鍦ㄦ憳瑕佺敓鎴愬悗鐙珛杩愯屼笉渚濊禆璇勫垎娴佺▼
  3. 涓€娆℃壒澶勭悊 80 绡囨枃绔狅紝token 娑堣€楄繙灏忎簬璇勫垎
  4. 瑕嗙洊鏃ф枃绔狅細宸叉湁涓枃鎽樿浣嗗叧閿瘝涓虹┖鐨勫叏閮ㄦ彁鍙?
瑙﹀彂鏃舵満?  - 瀹氭椂浠诲姟坰cheduler夛細姣?10 鍒嗛挓鑷姩杩愯
  - 鎵嬪姩瑙﹀彂歅OST /api/v1/admin/trigger-keywords
  - 閲囬泦鍚庤仈鍔細fetch_and_summary 瀹屾垚鍚庤嚜鍔ㄨЕ鍙?"""

import json
import logging
from typing import Optional
from uuid import UUID

from sqlalchemy import select, update, or_
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import settings
from ..models.article import Article
from .category_system import classify_by_keywords
from .config_service import get_config

logger = logging.getLogger(__name__)

KEYWORD_BATCH_SIZE = 80  # 鍏抽敭璇嶆彁鍙?prompt 鏋佺煭屼竴鎵瑰彲浠ュ鏇村

KEYWORD_PROMPT = """浣犳槸涓€涓?AI 鎶€鏈鍩熺殑鏍囩涓撳銆傝涓轰互涓嬫瘡绡囨枃绔犳彁鍙?3-5 涓妧鏈叧閿瘝銆?
瑕佹眰?- 鍏抽敭璇嶅簲璇ュ叿浣撱€佷笓涓氾紙濡?"RLHF", "Mixture of Experts", "KV Cache", "LoRA"夛紝涓嶈娉涙硾堝 "AI", "鏈哄櫒瀛︿範", "娣卞害瀛︿範"?- 浼樺厛閫夋嫨囩珷涓噸鐐硅璁虹殑鎶€鏈€佹ā鍨嬨€佹鏋躲€佹柟娉曘€佸伐鍏?- 涓嫳囧潎鍙紝浠ヤ笟鐣岄€氱敤鍙硶涓哄噯堝 CUDA銆丷AG銆佸悜閲忔暟鎹簱?- 濡傛灉囩珷鍐呭鍋忚涓氳祫璁?鍟嗕笟鎶ラ亾鑰岄潪鎶€鏈璁猴紝鍙互鎻愬彇鐩稿叧鍏徃鍚嶅拰浜у搧鍚嶄綔涓哄叧閿瘝

杈撳叆囩珷鍒楄〃?{articles_json}

杈撳嚭鏍煎紡氫弗鏍?JSON 瀵硅薄
{{
  "keywords": [
    {{"id": "囩珷 UUID", "keywords": ["鍏抽敭璇?", "鍏抽敭璇?", "鍏抽敭璇?"]}}
  ]
}}"""


def _build_keyword_prompt(articles: list[dict]) -> str:
    """鏋勫缓鍏抽敭璇嶆彁鍙?prompt"""
    articles_json = json.dumps(articles, ensure_ascii=False, indent=2)
    return KEYWORD_PROMPT.format(articles_json=articles_json)


def _parse_keywords(content: str) -> list[dict]:
    """瑙ｆ瀽 LLM 杩斿洖鐨勫叧閿瘝 JSON"""
    content = content.strip()
    if content.startswith("```"):
        lines = content.split("\n")
        content = "\n".join(lines[1:])
        if content.endswith("```"):
            content = content[:-3]
        content = content.strip()

    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        # 灏濊瘯淇鎴柇
        last_complete = content.rfind('"}')
        if last_complete > 0:
            end = content.find('}', last_complete + 2)
            if end > 0:
                repaired = content[:end + 1] + '\n  ]\n}'
            else:
                repaired = content[:last_complete + 2] + '\n  ]\n}'
            try:
                data = json.loads(repaired)
            except json.JSONDecodeError:
                logger.warning(f"Keyword JSON repair failed (len={len(content)})")
                return []
        else:
            logger.warning(f"Cannot parse keyword JSON (len={len(content)})")
            return []

    if isinstance(data, dict):
        return data.get("keywords", [])
    if isinstance(data, list):
        return data
    return []


async def extract_keywords(
    db: AsyncSession,
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    model: Optional[str] = None,
) -> int:
    """
    鎵归噺涓烘湁涓枃鎽樿浣嗘棤鍏抽敭璇嶇殑囩珷鎻愬彇鍏抽敭璇嶃€?
    鏌ヨ鏉′欢歴ummary_cn IS NOT NULL AND (keywords IS NULL OR keywords = '[]')
    瑕嗙洊鏃ф枃绔狅紙宸茶瘎鍒嗕絾鍏抽敭璇嶄负绌猴級鍜屾柊囩珷堝垰熸垚鎽樿鏈瘎鍒嗭級銆?
    杩斿洖鏈鎻愬彇浜嗗叧閿瘝鐨勬枃绔犳暟閲忋€?    """
    from openai import AsyncOpenAI

    api_key = api_key or await get_config("DEEPSEEK_API_KEY", default=settings.DEEPSEEK_API_KEY)
    if not api_key:
        logger.warning("DEEPSEEK_API_KEY not configured, skipping keyword extraction")
        return 0

    actual_base_url = base_url or await get_config(
        "DEEPSEEK_BASE_URL", default=settings.DEEPSEEK_BASE_URL
    )
    client = AsyncOpenAI(api_key=api_key, base_url=actual_base_url)

    # 鏌ヨ氭湁涓枃鎽樿銆佷絾鍏抽敭璇嶄负绌虹殑囩珷堣鐩栨棫囩珷?    result = await db.execute(
        select(Article)
        .where(
            Article.summary_cn.isnot(None),
            or_(
                Article.keywords.is_(None),
                Article.keywords == [],
            ),
        )
        .limit(KEYWORD_BATCH_SIZE)
    )
    articles = result.scalars().all()

    if not articles:
        return 0

    # 鏋勫缓璇锋眰
    article_dicts = [
        {
            "id": str(a.id),
            "title": a.title,
            "summary_cn": a.summary_cn or "",
            "summary": a.summary or "",
        }
        for a in articles
    ]

    prompt = _build_keyword_prompt(article_dicts)

    content = ""
    try:
        response = await client.chat.completions.create(
            model=model or await get_config("DEEPSEEK_MODEL", default=settings.DEEPSEEK_MODEL),
            messages=[
                {
                    "role": "system",
                    "content": "浣犲彧杈撳嚭 JSON 瀵硅薄屾牸寮忎负 {\"keywords\": [...]}銆備笉瑕佽緭鍑轰换浣曞叾浠栨枃瀛椼€?,
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.1,
            max_tokens=4096,
            response_format={"type": "json_object"},
        )
        content = response.choices[0].message.content or "{}"
        keyword_items = _parse_keywords(content)

    except Exception as e:
        err_msg = str(e)
        if "401" in err_msg or "Authentication" in err_msg:
            logger.error(f"攽 DeepSeek API Key 璁よ瘉澶辫触: {err_msg}")
        else:
            logger.error(f"Keyword extraction failed: {type(e).__name__}: {e}")
        return 0

    # 鍐欏叆缁撴灉
    extracted_count = 0
    for item in keyword_items:
        article_id = item.get("id")
        if not article_id:
            continue

        try:
            aid = UUID(article_id)
        except ValueError:
            continue

        keywords = item.get("keywords", [])
        if not keywords:
            continue

        # 鍏抽敭璇嶅垎绫绘槧灏?        llm_categories = classify_by_keywords(keywords)

        await db.execute(
            update(Article)
            .where(Article.id == aid)
            .values(keywords=keywords, categories=llm_categories)
        )
        extracted_count += 1

    await db.commit()
    logger.info(
        f"Extracted keywords for {extracted_count}/{len(articles)} articles "
        f"(batch of {KEYWORD_BATCH_SIZE})"
    )
    return extracted_count
