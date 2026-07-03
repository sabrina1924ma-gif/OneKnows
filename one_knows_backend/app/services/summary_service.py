"""
涓枃鎽樿寮傛熸垚鏈嶅姟 ?鐙珛浜庤川閲忔墦鍒嗘祦绋?
閲囬泦鍏ュ簱鍚庣珛鍗冲紓姝ョ敓鎴愪腑囨憳瑕侊紝涓嶇瓑鎵撳垎銆?涓?scoring_service 瑙ｈ€︼細鎽樿鏈嶅姟涓撴敞缈昏瘧/姒傛嫭屾墦鍒嗘湇鍔′笓娉ㄨ川閲忚瘎浼般€?
鎶€鏈鐐?
  - 鐙珛浜?scoring屽け璐ヤ笉褰卞搷鎵撳垎
  - 鎽樿浠呭熀浜?title + summary堝師濮嬫憳瑕侊級屼笉渚濊禆璇勫垎缁撴灉
  - v2: 浣跨敤鍔ㄦ€侀厤缃紙DB 浼樺厛?env 鍏滃簳?"""

import json
import logging

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import settings
from ..models.article import Article
from .config_service import get_config

logger = logging.getLogger(__name__)

SUMMARY_PROMPT = """浣犳槸涓€涓?AI 璧勮鎽樿鍔╂墜銆傝涓轰互涓嬫瘡绡囪嫳?AI 鎶€鏈枃绔犵敓鎴愪竴鍙ョ畝娲佺殑涓枃鎽樿銆?
瑕佹眰?1. 姣忔潯鎽樿 50-120 瀛楋紝瀹㈣鍑嗙‘鍦版鎷枃绔犳牳蹇冨唴瀹?2. 濡傛灉鍘熸枃鏍囬/鎽樿宸茬粡鏄腑囷紝灏嗗叾绮剧畝涓轰竴鍙ヨ瘽鎽樿鍗冲彲
3. 鎶€鏈湳璇娇ㄤ笟鐣岄€氱敤涓枃璇戝悕堝 fine-tuning掑井璋? benchmark掑熀鍑嗘祴璇? LLM掑ぇ璇█妯″瀷?4. 涓嶈娣诲姞"鏈枃"銆?杩欑瘒囩珷"绛夊紩瀵艰岀洿鎺ョ粰鍑哄唴瀹?5. 涓嶈娣诲姞涓昏璇勮鎴栬瘎浠?
杈撳叆鏄竴缁勬枃绔狅紙JSON 鏁扮粍夛紝姣忕瘒囩珷鍖呭惈 title堟爣棰橈級鍜?summary堝師濮嬭嫳囨憳瑕侊級銆?璇疯繑鍥炰竴涓?JSON 瀵硅薄宬ey 鏄枃绔犵储寮曪紙瀛楃涓叉牸寮忕殑 0, 1, 2...夛紝value 鏄腑囨憳瑕併€?
杩斿洖鏍煎紡绀轰緥?{"0": "OpenAI 鍙戝竷 GPT-5 棰勮鐗堬紝鍦ㄦ帹鐞嗗拰澶氭ā鎬佷换鍔′笂鍙栧緱鏄捐憲鎻愬崌", "1": "Meta 寮€婧?Llama-4 绯诲垪妯″瀷屾敮鎸?128K 涓婁笅囩獥鍙?}

浠ヤ笅鏄渶瑕佺敓鎴愭憳瑕佺殑囩珷鍒楄〃?""


async def generate_chinese_summaries(db: AsyncSession) -> int:
    """
    涓烘墍鏈夋湭熸垚涓枃鎽樿鐨勬枃绔犲紓姝ョ敓鎴愭憳瑕併€?
    杩斿洖瀹為檯熸垚浜嗘憳瑕佺殑囩珷鏁般€?    """
    # v2: 鍔ㄦ€侀厤缃紙DB 浼樺厛?env 鍏滃簳?    api_key = await get_config("DEEPSEEK_API_KEY", default=settings.DEEPSEEK_API_KEY)
    if not api_key:
        logger.warning("DEEPSEEK_API_KEY not configured, skipping summary generation")
        return 0

    # 鏌ヨ鏈敓鎴愪腑囨憳瑕佺殑囩珷堥渶瑕佽嚦灏戞湁鏍囬?    result = await db.execute(
        select(Article.id, Article.title, Article.summary)
        .where(
            Article.summary_cn.is_(None),
            Article.title.isnot(None),
        )
        .order_by(Article.fetched_at.desc())
        .limit(200)  # 姣忔鏈€澶氬鐞?200 绡?    )
    rows = result.all()

    if not rows:
        logger.info("No articles waiting for Chinese summary generation")
        return 0

    total = 0
    batch_size = await get_config(
        "SCORING_BATCH_SIZE", default=settings.SCORING_BATCH_SIZE, as_type=int
    )

    for i in range(0, len(rows), batch_size):
        batch = rows[i : i + batch_size]
        try:
            count = await _generate_batch(db, batch, api_key)
            total += count
            logger.info(f"   Summary batch {i//batch_size + 1}: {count}/{len(batch)} done")
        except Exception as e:
            logger.error(f"   Summary batch {i//batch_size + 1} failed: {e}")
            continue

    return total


async def _generate_batch(db: AsyncSession, batch: list[tuple], api_key: str) -> int:
    """涓轰竴鎵规枃绔犵敓鎴愪腑囨憳瑕?""
    from openai import AsyncOpenAI

    base_url = await get_config("DEEPSEEK_BASE_URL", default=settings.DEEPSEEK_BASE_URL)
    model = await get_config("DEEPSEEK_MODEL", default=settings.DEEPSEEK_MODEL)
    client = AsyncOpenAI(
        api_key=api_key,
        base_url=base_url,
    )

    # 鏋勫缓杈撳叆氬彧浼犳爣棰樺拰鍘熷鎽樿
    articles_input = []
    for row in batch:
        article_id, title, summary = row
        articles_input.append({
            "title": title or "",
            "summary": (summary or "")[:500],  # 鎴柇闀挎憳瑕?        })

    user_message = SUMMARY_PROMPT + "\n\n" + json.dumps(
        articles_input, ensure_ascii=False, indent=2
    )

    try:
        response = await client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "浣犳槸涓€涓笓涓氱殑鎶€鏈憳瑕佺炕璇戝姪鎵嬨€傝涓ユ牸鎸夌収瑕佹眰鐨?JSON 鏍煎紡杩斿洖缁撴灉銆?},
                {"role": "user", "content": user_message},
            ],
            temperature=0.3,
            max_tokens=4096,
        )

        content = response.choices[0].message.content or "{}"

        # 瑙ｆ瀽 JSON 缁撴灉
        result_map = _parse_summary_response(content)

        # 鎵归噺鏇存柊鏁版嵁搴?        count = 0
        for idx_str, summary_cn in result_map.items():
            try:
                idx = int(idx_str)
                if 0 <= idx < len(batch):
                    article_id = batch[idx][0]
                    await db.execute(
                        update(Article)
                        .where(Article.id == article_id)
                        .values(summary_cn=summary_cn[:200])
                    )
                    count += 1
            except (ValueError, IndexError):
                continue

        if count > 0:
            await db.commit()

        return count

    except Exception as e:
        err_msg = str(e)
        if "401" in err_msg or "Authentication" in err_msg:
            logger.error(
                f"攽 DeepSeek API Key 璁よ瘉澶辫触佽妫€鏌?API Key 鏄惁鏈夋晥銆俓n"
                f"   鑾峰彇?Key: https://platform.deepseek.com/\n"
                f"   閿欒璇︽儏: {err_msg}"
            )
        else:
            logger.error(f"DeepSeek summary generation error: {e}")
        raise


def _parse_summary_response(content: str) -> dict[str, str]:
    """瑙ｆ瀽 LLM 杩斿洖鐨勪腑囨憳瑕?JSON"""
    # 灏濊瘯鐩存帴瑙ｆ瀽
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        pass

    # 灏濊瘯鎻愬彇 JSON 瀵硅薄
    import re

    # 鍖归厤 ```json ... ``` 浠ｇ爜鍧?    match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", content, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass

    # 鍖归厤瑁?JSON 瀵硅薄
    match = re.search(r"\{.*\}", content, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass

    logger.warning(f"Failed to parse summary JSON response: {content[:200]}")
    return {}
