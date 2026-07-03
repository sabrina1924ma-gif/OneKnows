"""
绠＄悊鍚庡彴蹇嵎鎿嶄綔 ?涓€閿Е鍙戦噰闆?鎵撳垎/鏃ユ姤 + 绯荤粺璇婃柇

鎻愪緵?  1. POST 绔偣氱▼搴忓寲瑙﹀彂
  2. GET /panel 绔偣氭祻瑙堝櫒鎺у埗闈㈡澘椤甸潰
  3. GET /diagnostics 绔偣氱郴缁熺姸鎬佽瘖?
璁块棶歨ttp://localhost:8000/api/v1/admin/panel
"""

import logging
from datetime import date, datetime
from typing import Optional

from fastapi import APIRouter, Query
from fastapi.responses import HTMLResponse
from sqlalchemy import select, func

from ..database import async_session
from ..models.article import Article, QualityScore
from ..models.source import Source
from ..services.fetcher_service import run_all_fetchers
from ..services.scoring_service import score_articles
from ..services.report_service import generate_daily_report
from ..services.summary_service import generate_chinese_summaries
from ..services.keyword_service import extract_keywords

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/admin", tags=["admin-actions"])


# ======================== 瑙﹀彂绔偣 ========================

@router.post("/trigger-fetch")
async def trigger_fetch():
    """绔嬪嵆鎵ц涓€娆″叏閲忛噰闆?+ 鑷姩熸垚涓枃鎽樿"""
    logger.info("鈿?Manual trigger: fetch all sources")
    await run_all_fetchers()

    # 閲囬泦鍚庣珛鍗崇敓鎴愪腑囨憳瑕?+ 鎻愬彇鍏抽敭璇?    summary_count = 0
    keyword_count = 0
    async with async_session() as db:
        summary_count = await generate_chinese_summaries(db)
        if summary_count > 0:
            logger.info(f"   摑 Generated {summary_count} Chinese summaries")

        # 鎽樿熸垚鍚庣珛鍗虫彁鍙栧叧閿瘝
        keyword_count = await extract_keywords(db)
        if keyword_count > 0:
            logger.info(f"   彿锔? Extracted keywords for {keyword_count} articles")

    return {
        "ok": True,
        "action": "fetch",
        "message": (
            f"鍏ㄩ噺閲囬泦宸叉墽琛?
            + (f"屽凡熸垚 {summary_count} 绡囦腑囨憳瑕? if summary_count > 0 else "")
            + (f"屽凡鎻愬彇 {keyword_count} 绡囧叧閿瘝" if keyword_count > 0 else "")
        ),
    }


@router.post("/trigger-score")
async def trigger_score():
    """绔嬪嵆鎵ц涓€娆¤川閲忔墦鍒?""
    logger.info("鈿?Manual trigger: score articles")
    async with async_session() as db:
        count = await score_articles(db)
    return {
        "ok": True,
        "action": "score",
        "count": count,
        "message": f"宸蹭负 {count} 绡囨枃绔犳墦鍒? if count else "娌℃湁寰呮墦鍒嗘枃绔?,
    }


@router.post("/trigger-summary")
async def trigger_summary():
    """绔嬪嵆鎵ц涓€娆′腑囨憳瑕佺敓鎴?""
    logger.info("鈿?Manual trigger: generate Chinese summaries")
    async with async_session() as db:
        count = await generate_chinese_summaries(db)
    return {
        "ok": True,
        "action": "summary",
        "count": count,
        "message": f"宸蹭负 {count} 绡囨枃绔犵敓鎴愪腑囨憳瑕? if count else "娌℃湁寰呯敓鎴愭憳瑕佺殑囩珷",
    }


@router.post("/trigger-keywords")
async def trigger_keywords():
    """绔嬪嵆鎵ц涓€娆″叧閿瘝鎻愬彇"""
    logger.info("鈿?Manual trigger: extract keywords")
    async with async_session() as db:
        count = await extract_keywords(db)
    return {
        "ok": True,
        "action": "keywords",
        "count": count,
        "message": f"宸蹭负 {count} 绡囨枃绔犳彁鍙栧叧閿瘝" if count else "娌℃湁寰呮彁鍙栧叧閿瘝鐨勬枃绔?,
    }


@router.post("/trigger-report")
async def trigger_report(
    target_date: Optional[str] = Query(
        None,
        description="鎸囧畾鏃ユ湡 YYYY-MM-DD屼笉浼犲垯缁熻鍏ㄩ儴楂樿川閲忔枃绔?,
    ),
):
    """绔嬪嵆熸垚鏃ユ姤堝苟鎺ㄩ€佸埌椋炰功?""
    logger.info(
        f"鈿?Manual trigger: generate report "
        f"({'鍏ㄩ儴' if not target_date else target_date})"
    )

    async with async_session() as db:
        if target_date:
            try:
                parts = target_date.split("-")
                report_date = date(int(parts[0]), int(parts[1]), int(parts[2]))
            except (ValueError, IndexError):
                return {"ok": False, "message": f"鏃ユ湡鏍煎紡閿欒: {target_date}屽簲涓?YYYY-MM-DD"}
            report = await generate_daily_report(db, report_date)
        else:
            # 涓嶉檺鏃ユ湡屾敹褰曞叏閮ㄩ珮璐ㄩ噺囩珷
            report = await generate_daily_report(db, None)

    # 椋炰功鍒嗗彂
    from ..services.feishu_service import send_daily_report
    if report.article_count > 0:
        await send_daily_report(
            title=report.title,
            content=report.content,
            article_count=report.article_count,
        )

    return {
        "ok": True,
        "action": "report",
        "date": target_date or "鍏ㄩ儴",
        "article_count": report.article_count,
        "message": (
            f"鏃ユ姤宸茬敓鎴愶紙{report.article_count} 绡囬珮璐ㄩ噺囩珷?
            if report.article_count
            else f"鏆傛棤楂樿川閲忔枃绔犲彲熸垚鏃ユ姤坽report.report_date.isoformat()}?
        ),
    }


# ======================== 绯荤粺璇婃柇 ========================


@router.get("/diagnostics")
async def system_diagnostics():
    """
    绯荤粺鐘舵€佽瘖??甯姪鎺掓煡銆屾棩鎶ヤ负绌恒€嶇瓑闂銆?
    杩斿洖?      - 囩珷鎬绘暟 / 宸叉墦鍒?/ 楂樿川閲?/ 鏈墦鍒?      - 鍚勪俊鎭簮囩珷鏁?      - 鏈€杩戞墦鍒嗘椂闂?      - API 閰嶇疆鐘舵€?    """
    from ..config import settings

    async with async_session() as db:
        # 囩珷鎬绘暟
        total_result = await db.execute(select(func.count(Article.id)))
        total_articles = total_result.scalar() or 0

        # 宸叉墦鍒嗘枃绔?        scored_result = await db.execute(
            select(func.count(Article.id)).where(Article.quality_score.isnot(None))
        )
        scored_articles = scored_result.scalar() or 0

        # 楂樿川閲忔枃绔?        quality_result = await db.execute(
            select(func.count(Article.id)).where(Article.is_quality == True)
        )
        quality_articles = quality_result.scalar() or 0

        # 鏈墦鍒嗘枃绔?        unscored = total_articles - scored_articles

        # 鏈€杩戞墦鍒嗘椂闂?        last_score_result = await db.execute(
            select(QualityScore.scored_at).order_by(QualityScore.scored_at.desc()).limit(1)
        )
        last_score_time = last_score_result.scalar()

        # 鍚勪俊鎭簮囩珷鏁?        source_stats_result = await db.execute(
            select(
                Source.name, Source.slug,
                func.count(Article.id).label("count"),
                func.count(Article.id).filter(Article.is_quality == True).label("quality_count"),
            )
            .outerjoin(Article, Article.source_id == Source.id)
            .group_by(Source.id)
            .order_by(func.count(Article.id).desc())
        )
        source_stats = [
            {
                "name": row[0],
                "slug": row[1],
                "total": row[2],
                "quality": row[3] or 0,
            }
            for row in source_stats_result.all()
        ]

        # 鏈€杩?5 绡囨枃绔狅紙纭鏄惁鏈夋暟鎹叆搴擄級
        recent_result = await db.execute(
            select(Article.title, Article.quality_score, Article.is_quality, Article.fetched_at)
            .order_by(Article.fetched_at.desc())
            .limit(5)
        )
        recent_articles = [
            {
                "title": row[0][:80] if row[0] else "",
                "quality_score": float(row[1]) if row[1] else None,
                "is_quality": row[2],
                "fetched_at": row[3].isoformat() if row[3] else None,
            }
            for row in recent_result.all()
        ]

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
            "unscored": unscored,
            "quality": quality_articles,
        },
        "scoring": {
            "last_score_time": last_score_time.isoformat() if last_score_time else None,
            "status": (
                "姝ｅ父杩愯" if scored_articles > 0
                else "灏氭湭鎵撳垎" if total_articles > 0
                else "鏃犳枃绔犲彲鎵撳垎"
            ),
            "quality_ratio": f"{quality_articles}/{scored_articles}" if scored_articles > 0 else "N/A",
        },
        "daily_report_helper": (
            f"宸叉墦鍒?{scored_articles} 绡囷紝鍏朵腑楂樿川閲?{quality_articles} 绡囥€?
            f"{'鏃ユ姤搴旇兘姝ｅ父熸垚' if quality_articles > 0 else '闇€瑕佹洿澶氭枃绔犺揪鍒拌川閲忛槇鍊?(鈮? + str(settings.QUALITY_THRESHOLD) + ')'}"
        ),
        "by_source": source_stats,
        "recent_articles": recent_articles,
    }


# ======================== 鎺у埗闈㈡澘椤甸潰 ========================

CONTROL_PANEL_HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>OneKnows 路 鎺у埗闈㈡澘</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: #f8fafc; color: #1e293b; min-height: 100vh;
    display: flex; align-items: center; justify-content: center;
  }
  .container {
    background: #fff; border-radius: 16px; box-shadow: 0 4px 24px rgba(0,0,0,0.08);
    padding: 48px; max-width: 480px; width: 100%; text-align: center;
  }
  h1 { font-size: 24px; margin-bottom: 8px; }
  .subtitle { color: #64748b; font-size: 14px; margin-bottom: 32px; }
  .btn {
    display: block; width: 100%; padding: 16px 24px; margin-bottom: 12px;
    border: none; border-radius: 10px; font-size: 16px; font-weight: 600;
    cursor: pointer; transition: all 0.15s; color: #fff;
  }
  .btn:active { transform: scale(0.98); }
  .btn:disabled { opacity: 0.5; cursor: not-allowed; }
  .btn-fetch    { background: #3b82f6; }
  .btn-fetch:hover:not(:disabled)    { background: #2563eb; }
  .btn-summary  { background: #f59e0b; }
  .btn-summary:hover:not(:disabled)  { background: #d97706; }
  .btn-score    { background: #8b5cf6; }
  .btn-score:hover:not(:disabled)    { background: #7c3aed; }
  .btn-report   { background: #10b981; }
  .btn-report:hover:not(:disabled)   { background: #059669; }
  .result {
    margin-top: 24px; padding: 12px; border-radius: 8px;
    font-size: 14px; text-align: left; display: none;
  }
  .result.success { background: #ecfdf5; color: #065f46; display: block; }
  .result.error   { background: #fef2f2; color: #991b1b; display: block; }
  .back-link { display: block; margin-top: 20px; color: #3b82f6; font-size: 14px; text-decoration: none; }
  .back-link:hover { text-decoration: underline; }
  .spinner { display: inline-block; width: 14px; height: 14px; border: 2px solid rgba(255,255,255,0.3); border-top-color: #fff; border-radius: 50%; animation: spin 0.6s linear infinite; margin-left: 8px; vertical-align: middle; }
  @keyframes spin { to { transform: rotate(360deg); } }
</style>
</head>
<body>
<div class="container">
  <h1>鈿?OneKnows 鎺у埗闈㈡澘</h1>
  <p class="subtitle">蹇嵎瑙﹀彂鍚庡彴浠诲姟 路 鎿嶄綔缁撴灉瑙佷笅?/p>

  <button class="btn btn-fetch"  onclick="trigger('fetch')">
    攳 绔嬪嵆閲囬泦鍏ㄩ儴淇℃伅婧?  </button>
  <button class="btn btn-summary" style="background:#f59e0b" onclick="trigger('summary')">
    摑 熸垚涓枃鎽樿
  </button>
  <button class="btn btn-keywords" style="background:#f97316" onclick="trigger('keywords')">
    彿锔?鎻愬彇鍏抽敭璇?  </button>
  <button class="btn btn-score"  onclick="trigger('score')">
     绔嬪嵆瀵规湭鎵撳垎囩珷璇勫垎
  </button>
  <button class="btn btn-report" onclick="trigger('report')">
    摪 熸垚鏃ユ姤 + 椋炰功鎺ㄩ€?  </button>
  <button class="btn btn-diag" style="background:#6366f1" onclick="showDiagnostics()">
    敩 绯荤粺璇婃柇
  </button>

  <div id="result" class="result"></div>
  <div id="diag" style="text-align:left;margin-top:16px;font-size:13px;line-height:1.6"></div>

  <a href="/admin" class="back-link">?杩斿洖绠＄悊鍚庡彴</a>
</div>

<script>
async function trigger(action) {
  const btns = document.querySelectorAll('.btn');
  const resultEl = document.getElementById('result');

  // 绂佺敤鎵€鏈夋寜閽?  btns.forEach(b => { b.disabled = true; b.innerHTML += '<span class="spinner"></span>'; });

  resultEl.className = 'result';
  resultEl.textContent = '鈴?姝ｅ湪鎵ц?;

  try {
    const resp = await fetch('/api/v1/admin/trigger-' + action, { method: 'POST' });
    const data = await resp.json();

    if (data.ok) {
      resultEl.className = 'result success';
      resultEl.textContent = '鉁?' + data.message;
    } else {
      resultEl.className = 'result error';
      resultEl.textContent = '鉂?' + (data.message || '鏈煡閿欒');
    }
  } catch (e) {
    resultEl.className = 'result error';
    resultEl.textContent = '鉂?璇锋眰澶辫触: ' + e.message;
  }

  // 鎭㈠鎸夐挳
  btns.forEach(b => { b.disabled = false; b.innerHTML = b.innerHTML.replace(/<span.*?spinner.*?span>/g, ''); });
}

async function showDiagnostics() {
  const diagEl = document.getElementById('diag');
  diagEl.innerHTML = '<p style="color:#64748b">鈴?姝ｅ湪璇婃柇?/p>';
  try {
    const resp = await fetch('/api/v1/admin/diagnostics');
    const d = await resp.json();
    if (!d.ok) { diagEl.innerHTML = '<p style="color:#dc2626">鉂?' + d.message + '</p>'; return; }

    let html = '<div style="background:#f1f5f9;padding:12px;border-radius:8px;margin-top:8px">';
    html += '<p><b>搳 囩珷缁熻</b></p>';
    html += '<p>鎬绘暟: ' + d.articles.total + ' | 宸叉墦鍒? ' + d.articles.scored + ' | 鏈墦鍒? ' + d.articles.unscored + ' | <b style="color:#10b981">楂樿川閲? ' + d.articles.quality + '</b></p>';
    html += '<p><b> 鎵撳垎鐘舵€?</b> ' + d.scoring.status + ' | 鏈€杩戞墦鍒? ' + (d.scoring.last_score_time || '浠庢湭') + '</p>';
    html += '<p><b>攽 DeepSeek Key:</b> ' + (d.api_config.deepseek_key_configured ? '鉁?宸查厤缃? : '鉂?鏈厤缃?) + ' | 闃堝€? 鈮? + d.api_config.quality_threshold + '</p>';
    html += '<p style="color:#6366f1;margin-top:8px"><b>挕 ' + d.daily_report_helper + '</b></p>';
    if (d.by_source && d.by_source.length > 0) {
      html += '<p style="margin-top:8px"><b>摗 鍚勪俊鎭簮:</b></p>';
      d.by_source.forEach(s => {
        html += '<p style="font-size:12px;margin:2px 0">' + s.name + ': ' + s.total + ' 绡? + (s.quality > 0 ? ' (楂樿川閲?' + s.quality + ')' : '') + '</p>';
      });
    }
    if (d.recent_articles && d.recent_articles.length > 0) {
      html += '<p style="margin-top:8px"><b>晲 鏈€杩戝叆搴?</b></p>';
      d.recent_articles.forEach(a => {
        html += '<p style="font-size:11px;margin:1px 0;color:#64748b">' + a.title + (a.quality_score != null ? ' [鍒?' + a.quality_score + ']' : ' [鏈瘎鍒哴') + '</p>';
      });
    }
    html += '</div>';
    diagEl.innerHTML = html;
  } catch (e) {
    diagEl.innerHTML = '<p style="color:#dc2626">鉂?璇婃柇澶辫触: ' + e.message + '</p>';
  }
}
</script>
</body>
</html>"""


@router.get("/panel", response_class=HTMLResponse)
async def control_panel():
    """鎺у埗闈㈡澘椤甸潰 ?涓変釜鎸夐挳氶噰闆?/ 鎵撳垎 / 熸垚鏃ユ姤"""
    return HTMLResponse(content=CONTROL_PANEL_HTML)


# ======================== 鏃ユ姤鏌ョ湅鍣ㄩ〉闈?========================

REPORT_VIEWER_HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>鏃ユ姤鏌ョ湅 路 OneKnows</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans SC", Roboto, sans-serif;
    background: #f8fafc; color: #1e293b; min-height: 100vh;
  }
  .toolbar {
    background: #fff; border-bottom: 1px solid #e2e8f0; padding: 12px 24px;
    display: flex; align-items: center; gap: 16px; position: sticky; top: 0; z-index: 10;
  }
  .toolbar a { color: #3b82f6; text-decoration: none; font-size: 14px; }
  .toolbar a:hover { text-decoration: underline; }
  .toolbar .meta { color: #64748b; font-size: 13px; margin-left: auto; }
  .container {
    max-width: 860px; margin: 0 auto; padding: 32px 24px 80px;
  }
  .report-header { margin-bottom: 32px; }
  .report-header .date { color: #64748b; font-size: 13px; margin-bottom: 4px; }
  .report-header h1 { font-size: 28px; font-weight: 700; line-height: 1.3; }
  .report-header .stats {
    margin-top: 8px; font-size: 13px; color: #64748b;
  }
  .markdown-body { line-height: 1.85; font-size: 16px; }
  .markdown-body h1 { font-size: 1.7em; border-bottom: 2px solid #e2e8f0; padding-bottom: 8px; margin: 24px 0 12px; }
  .markdown-body h2 { font-size: 1.35em; border-bottom: 1px solid #e2e8f0; padding-bottom: 6px; margin: 20px 0 10px; }
  .markdown-body h3 { font-size: 1.15em; margin: 16px 0 8px; }
  .markdown-body p { margin: 10px 0; }
  .markdown-body ul, .markdown-body ol { padding-left: 24px; margin: 10px 0; }
  .markdown-body li { margin: 4px 0; }
  .markdown-body code { background: #f1f5f9; padding: 2px 6px; border-radius: 3px; font-size: 0.9em; font-family: "SF Mono", "Fira Code", monospace; }
  .markdown-body pre { background: #1e293b; color: #e2e8f0; padding: 16px 20px; border-radius: 8px; overflow-x: auto; margin: 12px 0; }
  .markdown-body pre code { background: none; color: inherit; padding: 0; font-size: 14px; }
  .markdown-body a { color: #3b82f6; text-decoration: underline; }
  .markdown-body blockquote { border-left: 4px solid #3b82f6; margin: 12px 0; padding: 8px 16px; color: #475569; background: #f8fafc; border-radius: 0 4px 4px 0; }
  .markdown-body strong { font-weight: 700; color: #0f172a; }
  .markdown-body table { border-collapse: collapse; margin: 12px 0; width: 100%; }
  .markdown-body th, .markdown-body td { border: 1px solid #e2e8f0; padding: 10px 14px; text-align: left; }
  .markdown-body th { background: #f8fafc; font-weight: 600; font-size: 14px; }
  .markdown-body td { font-size: 14px; }
  .markdown-body hr { border: none; border-top: 1px solid #e2e8f0; margin: 20px 0; }
  .markdown-body img { max-width: 100%; border-radius: 8px; }
  .loading { text-align: center; padding: 60px 0; color: #64748b; font-size: 16px; }
  .error { text-align: center; padding: 60px 0; color: #dc2626; }
</style>
</head>
<body>
<div class="toolbar">
  <a href="/admin/daily-report/list">?杩斿洖鏃ユ姤鍒楄〃</a>
  <span class="meta" id="meta"></span>
</div>
<div class="container">
  <div id="content" class="loading">鈴?姝ｅ湪鍔犺浇?/div>
</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/marked/12.0.0/marked.min.js"></script>
<script>
// REPORT_DATA_PLACEHOLDER
(function(){
  var report = typeof REPORT_DATA !== 'undefined' ? REPORT_DATA : null;
  if (!report || !report.title) {
    document.getElementById('content').className = 'error';
    document.getElementById('content').textContent = '鏈壘鍒拌鏃ユ姤';
    return;
  }
  document.title = report.title + ' 路 OneKnows';
  document.getElementById('meta').textContent = report.report_date + ' 路 ' + report.article_count + ' 绡囨枃绔?;
  var html = '<div class="report-header">';
  html += '<div class="date">' + report.report_date + '</div>';
  html += '<h1>' + report.title + '</h1>';
  html += '<div class="stats">摪 鏀跺綍 ' + report.article_count + ' 绡囬珮璐ㄩ噺囩珷 路 熸垚鏃堕棿 ' + new Date(report.generated_at).toLocaleString('zh-CN') + '</div>';
  html += '</div>';
  html += '<div class="markdown-body">' + marked.parse(report.content || '') + '</div>';
  document.getElementById('content').innerHTML = html;
})();
</script>
</body>
</html>"""


@router.get("/report/{report_id}", response_class=HTMLResponse)
async def view_report(report_id: str):
    """鏃ユ姤鏌ョ湅鍣??灏?Markdown 姝ｆ枃娓叉煋涓烘牸寮忓寲椤甸潰"""
    from uuid import UUID
    from ..database import async_session
    from ..models.daily_report import DailyReport
    from sqlalchemy import select

    # 浠庢暟鎹簱鍔犺浇鏃ユ姤鏁版嵁岀洿鎺ュ祵鍏ラ〉闈?    report_data = {}
    try:
        rid = UUID(report_id)
        async with async_session() as db:
            result = await db.execute(select(DailyReport).where(DailyReport.id == rid))
            report = result.scalar_one_or_none()
            if report:
                report_data = {
                    "id": str(report.id),
                    "title": report.title or "",
                    "content": report.content or "",
                    "report_date": report.report_date.isoformat() if report.report_date else "",
                    "article_count": report.article_count or 0,
                    "generated_at": report.generated_at.isoformat() if report.generated_at else "",
                }
    except Exception:
        pass

    # 灏嗘暟鎹敞鍏?HTML
    import json
    report_json = json.dumps(report_data, ensure_ascii=False)
    html = REPORT_VIEWER_HTML.replace(
        "// REPORT_DATA_PLACEHOLDER",
        f"var REPORT_DATA = {report_json};"
    )
    return HTMLResponse(content=html)
