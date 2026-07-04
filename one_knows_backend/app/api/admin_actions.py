import logging
from datetime import date, datetime
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Query
from fastapi.responses import HTMLResponse
from sqlalchemy import func, select

from ..database import async_session
from ..models.article import Article, QualityScore
from ..models.daily_report import DailyReport
from ..models.source import Source
from ..services.fetcher_service import run_all_fetchers
from ..services.keyword_service import extract_keywords
from ..services.report_service import generate_daily_report
from ..services.scoring_service import score_articles
from ..services.summary_service import generate_chinese_summaries

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/admin", tags=["admin-actions"])


@router.post("/trigger-fetch")
async def trigger_fetch():
    logger.info("Manual trigger: fetch all sources")
    fetched = await run_all_fetchers()
    async with async_session() as db:
        summary_count = await generate_chinese_summaries(db)
        keyword_count = await extract_keywords(db)
    return {
        "ok": True,
        "action": "fetch",
        "fetched": fetched,
        "summary_count": summary_count,
        "keyword_count": keyword_count,
        "message": "Fetch task completed",
    }


@router.post("/trigger-score")
async def trigger_score():
    async with async_session() as db:
        count = await score_articles(db)
    return {"ok": True, "action": "score", "count": count, "message": "Scoring task completed"}


@router.post("/trigger-summary")
async def trigger_summary():
    async with async_session() as db:
        count = await generate_chinese_summaries(db)
    return {"ok": True, "action": "summary", "count": count, "message": "Summary task completed"}


@router.post("/trigger-keywords")
async def trigger_keywords():
    async with async_session() as db:
        count = await extract_keywords(db)
    return {"ok": True, "action": "keywords", "count": count, "message": "Keyword task completed"}


@router.post("/trigger-report")
async def trigger_report(target_date: Optional[str] = Query(None, description="YYYY-MM-DD")):
    async with async_session() as db:
        if target_date:
            try:
                report_date = date.fromisoformat(target_date)
            except ValueError:
                return {"ok": False, "message": "Invalid date format, use YYYY-MM-DD"}
        else:
            report_date = None
        report = await generate_daily_report(db, report_date)
    return {
        "ok": True,
        "action": "report",
        "date": target_date or "all",
        "article_count": report.article_count,
        "message": "Report task completed",
    }


@router.get("/diagnostics")
async def system_diagnostics():
    from ..config import settings

    async with async_session() as db:
        total_articles = (await db.execute(select(func.count(Article.id)))).scalar() or 0
        scored_articles = (
            await db.execute(select(func.count(Article.id)).where(Article.quality_score.isnot(None)))
        ).scalar() or 0
        quality_articles = (
            await db.execute(select(func.count(Article.id)).where(Article.is_quality == True))
        ).scalar() or 0
        last_score_time = (
            await db.execute(select(QualityScore.scored_at).order_by(QualityScore.scored_at.desc()).limit(1))
        ).scalar()
        source_stats_result = await db.execute(
            select(Source.name, Source.slug, func.count(Article.id).label("count"))
            .outerjoin(Article, Article.source_id == Source.id)
            .group_by(Source.id)
        )

    return {
        "ok": True,
        "timestamp": datetime.now().isoformat(),
        "api_config": {
            "deepseek_key_configured": bool(settings.DEEPSEEK_API_KEY),
            "deepseek_model": settings.DEEPSEEK_MODEL,
            "quality_threshold": settings.QUALITY_THRESHOLD,
        },
        "articles": {
            "total": total_articles,
            "scored": scored_articles,
            "unscored": total_articles - scored_articles,
            "quality": quality_articles,
        },
        "scoring": {
            "last_score_time": last_score_time.isoformat() if last_score_time else None,
            "status": "ready" if total_articles else "empty",
        },
        "by_source": [
            {"name": row[0], "slug": row[1], "total": row[2] or 0}
            for row in source_stats_result.all()
        ],
    }


CONTROL_PANEL_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>OneKnows Admin Panel</title>
<style>
body { font-family: system-ui, sans-serif; margin: 40px; color: #0f172a; }
button { display: block; width: 260px; margin: 8px 0; padding: 10px 14px; }
pre { background: #f1f5f9; padding: 16px; border-radius: 8px; }
</style>
</head>
<body>
<h1>OneKnows Admin Panel</h1>
<button onclick="run('fetch')">Fetch</button>
<button onclick="run('summary')">Summaries</button>
<button onclick="run('keywords')">Keywords</button>
<button onclick="run('score')">Score</button>
<button onclick="run('report')">Report</button>
<button onclick="diagnostics()">Diagnostics</button>
<pre id="result">Ready</pre>
<script>
async function run(action) {
  const response = await fetch('/api/v1/admin/trigger-' + action, { method: 'POST' });
  document.getElementById('result').textContent = JSON.stringify(await response.json(), null, 2);
}
async function diagnostics() {
  const response = await fetch('/api/v1/admin/diagnostics');
  document.getElementById('result').textContent = JSON.stringify(await response.json(), null, 2);
}
</script>
</body>
</html>"""


@router.get("/panel", response_class=HTMLResponse)
async def control_panel():
    return HTMLResponse(content=CONTROL_PANEL_HTML)


@router.get("/report/{report_id}", response_class=HTMLResponse)
async def view_report(report_id: str):
    async with async_session() as db:
        result = await db.execute(select(DailyReport).where(DailyReport.id == UUID(report_id)))
        report = result.scalar_one_or_none()
    if not report:
        return HTMLResponse("<h1>Report not found</h1>", status_code=404)
    return HTMLResponse(
        f"<html><head><meta charset='UTF-8'><title>{report.title}</title></head>"
        f"<body><h1>{report.title}</h1><pre>{report.content}</pre></body></html>"
    )
