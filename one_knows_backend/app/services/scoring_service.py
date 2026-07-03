"""
AI 璐ㄩ噺鎵撳垎绠＄嚎

娴佺▼?1. 瀹氭椂浠诲姟妫€鏌ユ湭鎵撳垎囩珷
2. 鎸?SCORING_BATCH_SIZE 鍒嗘壒
3. 閫佸叆 DeepSeek API 鎵归噺璇勫垎堝己鍒?JSON 缁撴瀯鍖栬緭鍑猴級
4. 瑙ｆ瀽缁撴灉屽啓鍏?quality_scores 琛?5. 鏇存柊 articles 琛ㄧ殑 quality_score / is_quality / keywords / categories

v2 鏀硅繘:
  - response_format={"type": "json_object"} 寮哄埗鍚堟硶 JSON
  - 姣忕淮搴﹂檮甯﹁瘎鍒嗗師鍥狅紙鈮?00瀛楋級
  - JSON 淇鍥為€€闃叉鎴柇
"""

import json
import logging
from typing import Optional
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import settings
from ..models.article import Article, QualityScore
from .category_system import classify_by_keywords, CATEGORIES
from .config_service import get_config

logger = logging.getLogger(__name__)

SCORING_PROMPT = """浣犳槸涓€涓?AI 棰嗗煙鐨勫唴瀹硅川閲忚瘎瀹′笓瀹躲€傝鎸夌収浠ヤ笅缁熶竴鏍囧噯瀵规瘡绡囨枃绔犺繘琛岃川閲忚瘎浼般€?
鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺?缁熶竴鎵撳垎鏍囧噯堟瘡椤?0-10 鍒嗭級
鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺?
銆愭椂鏁堟€?timeliness銆戜俊鎭殑"伴矞搴?
  9-10?4h 鍐呴噸澶у彂甯?绐佺牬/浜嬩欢
  7-8? 杩?3 澶╄涓氬姩鎬併€佷細璁€佹柊宸ュ叿
  5-6? 杩戜竴鍛ㄦ妧鏈枃绔犮€佹暀绋嬫洿?  3-4? 杩戜竴鏈堥€氱敤鎶€鏈垎浜?  0-2? 鏃犳椂闂存爣璁拌繃鏃跺唴瀹?
銆愪俊鎭瘑搴?density銆戝唴瀹圭殑"骞茶揣閲?
  9-10氬惈鍏蜂綋浠ｇ爜/benchmark/鏋舵瀯鍥?鍏紡/鍙鐜板疄楠?  7-8? 鏈夋槑纭妧鏈柟妗堛€佸姣斿垎鏋愩€佸疄鐜扮粏鑺?  5-6? 鏈夊疄璐ㄨ鐐逛絾缂烘繁鍏ョ粏鑺?  3-4? 伴椈蹇銆佺畝瑕佸叕鍛?  0-2? 鏍囬鍏氥€佹按囥€佽惀閿€鎺ㄥ箍

銆愬疄ㄦ€?usefulness銆戝 AI 浠庝笟鑰呯殑"鍙搷浣滀环鍊?
  9-10氬彲鐩存帴钀藉湴规/浠ｇ爜/閰嶇疆
  7-8? 鎻愪緵鍙傝€冩€濊矾銆侀€夊瀷寤鸿銆佽俯鍧戠粡楠?  5-6? 鏈夊府鍔╀絾闇€娑堝寲鎻愮偧
  3-4? 浠呬俊鎭憡鐭ワ紝甯姪鏈夐檺
  0-2? 鏃犲疄ㄤ环鍊奸€氱/鍏崷/骞垮憡

銆愭柊棰栧害 novelty銆戝唴瀹圭殑"鐙壒鎬?
  9-10氶娆℃姤閬?版柟娉?版灦鏋?鍘熷垱鐮旂┒
  7-8? 鍒涙柊搴旂敤/闈炴樉鑰屾槗瑙佺粍鍚?鐙壒瑙嗚
  5-6? 宸叉湁鎶€鏈綊绾虫€荤粨銆佸父瑙佹柟妗堟敼杩?  3-4? 甯歌鏁欑▼閲嶅銆佸ぇ浼楀寲鍐呭
  0-2? 瀹屽叏閲嶅/娲楃/鏈哄櫒缈昏瘧

鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺?璇勫垎鍘熷洜堟瘡缁村害蹇呭～屸墹100瀛楋級
鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺?
涓烘瘡涓淮搴︾殑鍒嗘暟鍐欎竴鍙ュ叿浣撳師鍥狅紝璇存槑涓轰粈涔堢粰杩欎釜鍒嗐€傝姹傦細
- 涓嶈鐓ф惉璇勫垎鏍囧噯鍘熸枃岃缁撳悎囩珷鍐呭鍏蜂綋璇存槑
- 鏍煎紡氬垎鍊间负 X 鏄洜涓衡€︹€︼紙渚嬪?鍒嗗€间负 8 鏄洜涓?Anthropic 鍙戝竷浜嗘柊瀹夊叏妗嗘灦屾槸杩?24h 鍐呯殑閲嶅ぇ伴椈"?- 姣忎釜鍘熷洜 20-100 瀛?
鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺?鍒嗙被褰掑睘
鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺?{fixed_categories}

姣忎釜囩珷閫?1-2 涓渶鍖归厤鐨勫垎绫?slug屾娊鍙?3-5 涓妧鏈叧閿瘝銆?
杈撳叆囩珷鍒楄〃?{articles_json}

鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺?杈撳嚭鏍煎紡氫弗鏍?JSON 瀵硅薄宬ey 涓?"scores"寁alue 涓鸿瘎鍒嗘暟缁?鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺?
{{
  "scores": [
    {{
      "id": "囩珷 UUID",
      "timeliness": 8,
      "timeliness_reason": "鍒嗗€间负 8 鏄洜涓?Anthropic 鍙戝竷板畨鍏ㄦ鏋讹紝灞炰簬 24h 鍐呴噸澶ц涓氭柊闂?,
      "density": 7,
      "density_reason": "鍒嗗€间负 7 鏄洜涓烘枃绔犺缁嗘弿杩颁簡妗嗘灦鐨勬妧鏈灦鏋勫拰瀹夊叏鏈哄埗",
      "usefulness": 9,
      "usefulness_reason": "鍒嗗€间负 9 鏄洜涓?AI 瀹夊叏浠庝笟鑰呭彲鐩存帴鍙傝€冭妗嗘灦鏀硅繘鐜版湁绯荤粺",
      "novelty": 8,
      "novelty_reason": "鍒嗗€间负 8 鏄洜涓烘彁鍑轰簡鍏ㄦ柊鐨?AI 瀹夊叏规硶璁猴紝闈炲凡鏈夋柟妗堢殑绠€鍗曟敼杩?,
      "keywords": ["Anthropic", "AI safety", "framework"],
      "categories": ["ai-safety"]
    }}
  ]
}}"""


def _repair_truncated_json(content: str) -> dict:
    """淇琚埅殑 JSON ?鎵惧埌鏈€鍚庝竴涓畬鏁村璞★紝琛ュ叏缁撴瀯"""
    content = content.strip()
    # 灏濊瘯鎵炬渶鍚庝竴涓畬鏁寸殑 score 瀵硅薄
    last_complete = content.rfind('"}')
    if last_complete > 0:
        end = content.find('}', last_complete + 2)
        if end > 0:
            repaired = content[:end + 1] + '\n  ]\n}'
        else:
            repaired = content[:last_complete + 2] + '\n  ]\n}'
    else:
        last_brace = content.rfind('}')
        if last_brace > 0:
            repaired = content[:last_brace + 1] + '\n  ]\n}'
        else:
            raise json.JSONDecodeError("Cannot repair", content, len(content))

    logger.warning(
        f"JSON truncated (orig {len(content)} chars), repaired to {len(repaired)} chars"
    )
    return json.loads(repaired)


def _build_scoring_prompt(articles: list[dict]) -> str:
    """鏋勫缓鎵撳垎 prompt"""
    categories_desc = "\n".join(
        f"- {c['slug']}: {c['name']}坽c['description']}?
        for c in CATEGORIES
    )
    articles_json = json.dumps(articles, ensure_ascii=False, indent=2)
    return SCORING_PROMPT.format(
        fixed_categories=categories_desc,
        articles_json=articles_json,
    )


def _parse_scores(content: str) -> list[dict]:
    """瑙ｆ瀽 LLM 杩斿洖鐨勮瘎鍒?JSON屾敮鎸佹柊鏃т袱绉嶆牸寮?""
    content = content.strip()
    # 娓呯悊 markdown 鍖呰９
    if content.startswith("```"):
        lines = content.split("\n")
        content = "\n".join(lines[1:])
        if content.endswith("```"):
            content = content[:-3]
        content = content.strip()

    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        data = _repair_truncated_json(content)

    # 鍏煎鏃ф牸寮忥紙瑁告暟缁勶級鍜屾柊鏍煎紡坽"scores": [...]}?    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        return data.get("scores", [])
    return []


async def score_articles(
    db: AsyncSession,
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    model: Optional[str] = None,
) -> int:
    """
    鎵归噺瀵规湭鎵撳垎囩珷杩涜璐ㄩ噺璇勪及銆?    杩斿洖鏈鎵撳垎鐨勬枃绔犳暟閲忋€?    """
    from openai import AsyncOpenAI

    # v2: 鍔ㄦ€侀厤缃紙DB 浼樺厛?env 鍏滃簳?    api_key = api_key or await get_config("DEEPSEEK_API_KEY", default=settings.DEEPSEEK_API_KEY)
    if not api_key:
        logger.warning("DEEPSEEK_API_KEY not configured, skipping scoring")
        return 0

    actual_base_url = base_url or await get_config(
        "DEEPSEEK_BASE_URL", default=settings.DEEPSEEK_BASE_URL
    )
    client = AsyncOpenAI(
        api_key=api_key,
        base_url=actual_base_url,
    )

    # 鏌ヨ鏈墦鍒嗙殑囩珷
    batch_size = await get_config(
        "SCORING_BATCH_SIZE", default=settings.SCORING_BATCH_SIZE, as_type=int
    )
    quality_threshold = await get_config(
        "QUALITY_THRESHOLD", default=settings.QUALITY_THRESHOLD, as_type=int
    )
    result = await db.execute(
        select(Article)
        .where(Article.quality_score.is_(None))
        .limit(batch_size)
    )
    articles = result.scalars().all()

    if not articles:
        return 0

    # 鏋勫缓璇锋眰
    article_dicts = [
        {
            "id": str(a.id),
            "title": a.title,
            "summary": a.summary or "",
        }
        for a in articles
    ]

    prompt = _build_scoring_prompt(article_dicts)

    content = ""
    try:
        response = await client.chat.completions.create(
            model=model or await get_config("DEEPSEEK_MODEL", default=settings.DEEPSEEK_MODEL),
            messages=[
                {
                    "role": "system",
                    "content": "浣犳槸涓€涓弗鏍肩殑 AI 鍐呭璐ㄩ噺璇勫涓撳銆備綘鍙緭鍑?JSON 瀵硅薄屾牸寮忎负 {\"scores\": [...]}銆備笉瑕佽緭鍑轰换浣曞叾浠栨枃瀛椼€佹敞閲婃垨 markdown銆?
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.1,
            max_tokens=8192,
            response_format={"type": "json_object"},  # v2: 寮哄埗鍚堟硶 JSON
        )

        content = response.choices[0].message.content or "{}"
        scores = _parse_scores(content)

    except json.JSONDecodeError as e:
        logger.error(
            f"LLM returned invalid JSON (length={len(content)}): {e}\n"
            f"Raw content (first 500 chars): {content[:500]}"
        )
        return 0
    except Exception as e:
        err_msg = str(e)
        if "401" in err_msg or "Authentication" in err_msg:
            logger.error(
                f"攽 DeepSeek API Key 璁よ瘉澶辫触乗n"
                f"   鑾峰彇?Key: https://platform.deepseek.com/\n"
                f"   閿欒璇︽儏: {err_msg}"
            )
        else:
            logger.error(
                f"LLM scoring failed: {type(e).__name__}: {e}\n"
                f"API key configured: {bool(api_key)}, "
                f"Base URL: {base_url or settings.DEEPSEEK_BASE_URL}"
            )
        return 0

    # 鍐欏叆缁撴灉
    scored_count = 0
    quality_count = 0
    for item in scores:
        article_id = item.get("id")
        if not article_id:
            continue

        try:
            aid = UUID(article_id)
        except ValueError:
            continue

        timeliness = int(item.get("timeliness", 0))
        density = int(item.get("density", 0))
        usefulness = int(item.get("usefulness", 0))
        novelty = int(item.get("novelty", 0))
        total = timeliness + density + usefulness + novelty
        keywords = item.get("keywords", [])
        llm_categories = item.get("categories", [])

        # 璇勫垎鍘熷洜 ?鎴柇鍒?100 瀛?        def _reason(key: str) -> str | None:
            r = item.get(key, "")
            return str(r)[:100] if r else None

        # 鍏抽敭璇嶅垎绫绘槧灏?        if not llm_categories:
            llm_categories = classify_by_keywords(keywords)

        is_quality = total >= quality_threshold
        if is_quality:
            quality_count += 1

        # 鍐欏叆 quality_scores 琛?        qs = QualityScore(
            article_id=aid,
            timeliness=timeliness,
            timeliness_reason=_reason("timeliness_reason"),
            density=density,
            density_reason=_reason("density_reason"),
            usefulness=usefulness,
            usefulness_reason=_reason("usefulness_reason"),
            novelty=novelty,
            novelty_reason=_reason("novelty_reason"),
            total_score=total,
            keywords=keywords,
            categories=llm_categories,
            llm_response=json.dumps(item, ensure_ascii=False),
        )
        db.add(qs)

        # 鏇存柊 articles 琛?        await db.execute(
            update(Article)
            .where(Article.id == aid)
            .values(
                quality_score=total,
                is_quality=is_quality,
                keywords=keywords,
                categories=llm_categories,
            )
        )

        scored_count += 1

    await db.commit()
    logger.info(
        f"Scored {scored_count} articles, {quality_count} marked as quality "
        f"(threshold={quality_threshold})"
    )
    return scored_count
