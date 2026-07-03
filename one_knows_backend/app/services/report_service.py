"""
鏃ユ姤熸垚鏈嶅姟

姣忓ぉ鏃╀笂 5 鐐硅嚜鍔ㄧ敓鎴愭槰鏃ユ棩鎶ワ紙ㄦ埛鏃╀笂 6 鐐归€氬嫟鏃剁湅夈€?鏃ユ姤鏍煎紡歁arkdown屾寜鍒嗙被缁勭粐囩珷閾炬帴銆?"""

import json
import logging
from datetime import date, timedelta, datetime

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import settings
from ..models.article import Article
from ..models.daily_report import DailyReport
from .category_system import CATEGORIES
from .config_service import get_config

logger = logging.getLogger(__name__)

REPORT_SYSTEM_PROMPT = """浣犳槸 AI 璧勮鏃ユ姤鐨勭紪杈戙€傝鏍规嵁鎻愪緵鐨勬枃绔犲垪琛紝熸垚涓€浠戒笓涓氥€佺畝娲佺殑 Markdown 鏍煎紡鏃ユ姤銆?
瑕佹眰?1. 鏃ユ姤鏍囬鏍煎紡?AI 璧勮鏃ユ姤 ?YYYY-MM-DD"
2. 寮€澶存湁涓€娈?浠婃棩瑕侀椈"岄€夊嚭鍒嗘暟鏈€楂樼殑 3-5 鏉★紝姣忔潯涓€鍙ヨ瘽姒傛嫭
3. 鎸夊垎绫荤粍缁囧墿浣欐枃绔狅紝鎵€鏈夋枃绔犲潎涓轰紭璐ㄦ枃绔狅紙璐ㄩ噺鍒嗏墺闃堝€硷級屾瘡涓垎绫讳笅鎸夎川閲忓垎浠庨珮鍒颁綆鎺掑垪屽彇鍓?10 鏉★紝姣忔潯鏍煎紡? [鏍囬](URL)
4. 鏈熬闄勭粺璁★細"鏈棩鍏辨敹褰?N 绡囬珮璐ㄩ噺 AI 璧勮"
5. 璇█椋庢牸氫笓涓氫絾涓嶇敓纭紝鎶€鏈湳璇噯纭?6. 涓嶈娣诲姞浠讳綍浣犵殑涓昏璇勮鎴栧垎鏋?7. 鏃ユ姤涓殑鎵€鏈夐摼鎺ヤ娇?Markdown 鏍煎紡 [鏍囬](URL)岀‘淇濋摼鎺ュ畬鏁村彲鐐瑰嚮"""


async def generate_daily_report(
    db: AsyncSession,
    target_date: date | None = None,
    api_key: str | None = None,
) -> DailyReport:
    """
    熸垚鏃ユ姤銆?
    target_date: 鎸囧畾鏃ユ湡鍒欎粎鏀跺綍璇ユ棩囩珷汵one 鍒欐敹褰曞叏閮ㄩ珮璐ㄩ噺囩珷銆?    閫氳繃 LLM 鏁寸悊涓?Markdown 鏃ユ姤銆?    """
    # 鏌ヨ楂樿川閲忔枃绔?    if target_date:
        day_start = datetime(target_date.year, target_date.month, target_date.day)
        day_end = day_start + timedelta(days=1)
        query = (
            select(Article)
            .where(
                Article.is_quality == True,
                Article.published_at >= day_start,
                Article.published_at < day_end,
            )
            .order_by(Article.quality_score.desc())
        )
    else:
        # 鍏ㄩ儴楂樿川閲忔枃绔狅紙鎸夎瘎鍒嗗€掑簭屼笉闄愭棩鏈燂級
        query = (
            select(Article)
            .where(Article.is_quality == True)
            .order_by(Article.quality_score.desc())
            .limit(200)  # 闃叉囩珷杩囧瀵艰嚧 prompt 瓒呴暱
        )

    result = await db.execute(query)
    articles = result.scalars().all()
    report_date = target_date or date.today()

    if not articles:
        # 娌℃湁楂樿川閲忔枃绔犳椂熸垚绠€鍗曠殑绌烘棩鎶?        report = DailyReport(
            report_date=report_date,
            title=f"AI 璧勮鏃ユ姤 ?{report_date.isoformat()}",
            content=f"# AI 璧勮鏃ユ姤 ?{report_date.isoformat()}\n\n浠婃棩鏆傛棤楂樿川閲?AI 璧勮鏀跺綍銆?,
            article_count=0,
        )
        db.add(report)
        await db.commit()
        return report

    # 鎸夊垎绫荤粍缁囷紝姣忎釜鍒嗙被鍐呮寜璐ㄩ噺鍒嗙敱楂樺埌浣庢帓搴?    categorized: dict[str, list[dict]] = {}
    for a in articles:
        cats = a.categories or ["other"]
        for c in cats:
            if c not in categorized:
                categorized[c] = []
            categorized[c].append({
                "title": a.title,
                "url": a.url,
                "source": a.source.slug if a.source else "unknown",
                "score": float(a.quality_score) if a.quality_score else 0,
            })

    # 姣忎釜鍒嗙被鍐呯殑囩珷鎸夎川閲忓垎鍊掑簭鎺掑垪
    for cat_items in categorized.values():
        cat_items.sort(key=lambda x: x["score"], reverse=True)

    # 鏋勫缓 LLM 璇锋眰
    effective_api_key = api_key or await get_config("DEEPSEEK_API_KEY", default=settings.DEEPSEEK_API_KEY)
    if effective_api_key:
        try:
            content = await _llm_generate_report(articles, categorized, report_date, effective_api_key)
        except Exception as e:
            logger.error(f"LLM report generation failed: {e}, falling back to template")
            content = _template_generate_report(articles, categorized, report_date)
    else:
        content = _template_generate_report(articles, categorized, report_date)

    # 妫€鏌ユ槸鍚﹀凡瀛樺湪堣鐩栨洿帮級
    existing = await db.execute(
        select(DailyReport).where(DailyReport.report_date == report_date)
    )
    report = existing.scalar_one_or_none()

    if report:
        report.content = content
        report.article_count = len(articles)
    else:
        report = DailyReport(
            report_date=report_date,
            title=f"AI 璧勮鏃ユ姤 ?{report_date.isoformat()}",
            content=content,
            article_count=len(articles),
        )
        db.add(report)

    await db.commit()
    logger.info(f"Daily report generated for {report_date.isoformat()}: {len(articles)} articles")
    return report


def _template_generate_report(
    articles: list[Article],
    categorized: dict[str, list[dict]],
    target_date: date,
) -> str:
    """妯℃澘鍖栫敓鎴愭棩鎶ワ紙涓嶄緷璧?LLM?""
    lines = [f"# AI 璧勮鏃ユ姤 ?{target_date.isoformat()}", ""]

    # Top 5
    lines.append("## 浠婃棩瑕侀椈")
    lines.append("")
    for a in articles[:5]:
        lines.append(f"- [{a.title}]({a.url})")
    lines.append("")

    # 鎸夊垎绫?    cat_map = {c["slug"]: c["name"] for c in CATEGORIES}
    for slug, items in categorized.items():
        cat_name = cat_map.get(slug, slug)
        lines.append(f"## {cat_name}")
        lines.append("")
        for item in items[:10]:  # 姣忎釜鍒嗙被鏈€澶?10 鏉?            lines.append(f"- [{item['title']}]({item['url']})")
        lines.append("")

    lines.append(f"---")
    lines.append(f"鏈棩鍏辨敹褰?**{len(articles)}** 绡囬珮璐ㄩ噺 AI 璧勮銆?)
    return "\n".join(lines)


async def _llm_generate_report(
    articles: list[Article],
    categorized: dict[str, list[dict]],
    target_date: date,
    api_key: str | None = None,
) -> str:
    """閫氳繃 LLM 熸垚鏃ユ姤"""
    from openai import AsyncOpenAI

    base_url = await get_config("DEEPSEEK_BASE_URL", default=settings.DEEPSEEK_BASE_URL)
    client = AsyncOpenAI(
        api_key=api_key,
        base_url=base_url,
    )

    articles_json = json.dumps(
        [
            {
                "title": a.title,
                "url": a.url,
                "summary": a.summary or "",
                "categories": a.categories or [],
                "source": a.source.slug if a.source else "unknown",
            }
            for a in articles[:100]  # 鏈€澶?100 绡囬€佸叆 LLM
        ],
        ensure_ascii=False,
        indent=2,
    )

    response = await client.chat.completions.create(
        model=await get_config("DEEPSEEK_MODEL", default=settings.DEEPSEEK_MODEL),
        messages=[
            {"role": "system", "content": REPORT_SYSTEM_PROMPT},
            {"role": "user", "content": f"鏃ユ湡歿target_date.isoformat()}\n\n囩珷鍒楄〃歕n{articles_json}"},
        ],
        temperature=0.3,
        max_tokens=4096,
    )

    return response.choices[0].message.content or _template_generate_report(
        articles, categorized, target_date
    )
