"""
瀹氭椂浠诲姟璋冨害 ?鍩轰簬 APScheduler 鐨勫紓姝ヨ皟搴﹀紩鎿?
鎵€鏈夊畾鏃朵换鍔″湪姝ら泦涓鐞嗭紝鍖呮嫭?
  浠诲姟                     棰戠巼            璇存槑
  鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€
  鍏ㄩ噺閲囬泦 (fetch_all)     姣?30 鍒嗛挓      鎵ц鎵€鏈夊惎ㄤ俊鎭簮鐨勯噰闆?  璐ㄩ噺鎵撳垎 (score_articles) 姣?15 鍒嗛挓      妫€鏌ユ湭鎵撳垎囩珷屾壒閲忛€佸叆 LLM
  鏃ユ姤熸垚 (daily_report)   姣忓ぉ 5:00 AM    姹囨€绘槰鏃ユ枃绔狅紝熸垚 Markdown 鏃ユ姤
  鍏抽敭璇嶇洃鎺?(keyword_monitor) 姣忓懆鏃ュ噷鏅?2:00  鍒嗘瀽 other 鍒嗙被涓殑楂橀璇?
璁捐鍐崇瓥?  - 浣跨敤 IntervalTrigger 鑰岄潪姣忎釜 source 鐙珛 cron圴1 绠€鍗曚紭鍏堬級
  - 閲囬泦鍜屾墦鍒嗗垎绂伙紝閬垮厤閲囬泦闃诲鎵撳垎
  - 鏃ユ姤鏃堕棿 settable via config圖AILY_REPORT_HOUR?
娉ㄦ剰?  - 濡傛灉 DEEPSEEK_API_KEY 鏈厤缃紝鎵撳垎鍜屾姤鍛婁换鍔′細闈欓粯璺宠繃堜笉鎶ラ敊?"""

import logging
from datetime import date, timedelta

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger

from .config import settings
from .database import async_session
from .services.fetcher_service import run_all_fetchers
from .services.scoring_service import score_articles
from .services.report_service import generate_daily_report
from .services.summary_service import generate_chinese_summaries
from .services.keyword_service import extract_keywords
from .services.category_system import monitor_other_keywords
from .services.feishu_service import send_daily_report
from .services.cleanup_service import cleanup_non_quality_articles

logger = logging.getLogger(__name__)

# 鍏ㄥ眬璋冨害鍣ㄥ疄渚??鍦?main.py 鐨?lifespan 涓惎鍔ㄥ拰鍋滄
scheduler = AsyncIOScheduler(timezone=settings.DAILY_REPORT_TIMEZONE)


# ======================== 浠诲姟瀹氫箟 ========================

async def _run_fetchers():
    """
    閲囬泦浠诲姟 ?鎵ц鎵€鏈夊惎ㄧ殑淇℃伅婧愰噰闆?
    娴佺▼?      1. 浠庢暟鎹簱璇诲彇 enabled=true 鐨勬墍鏈?sources
      2. 鏍规嵁 source.slug 鏌ユ壘宸叉敞鍐岀殑 Fetcher 绫?      3. 鎵ц閲囬泦 ?鍘婚噸 ?鍏ュ簱
      4. 鏇存柊 source.last_crawled_at
      5. 寮傚父闅旂氬崟涓噰闆嗗櫒澶辫触涓嶅奖鍝嶅叾浠栭噰闆嗗櫒
    """
    logger.info("攳 Scheduled: running all fetchers...")
    await run_all_fetchers()

    # 閲囬泦鍚庣珛鍗崇敓鎴愪腑囨憳瑕?    async with async_session() as db:
        summary_count = await generate_chinese_summaries(db)
        if summary_count > 0:
            logger.info(f"   摑 Generated {summary_count} Chinese summaries")

        # 鎽樿熸垚鍚庣珛鍗虫彁鍙栧叧閿瘝堢嫭绔嬩簬璇勫垎?        keyword_count = await extract_keywords(db)
        if keyword_count > 0:
            logger.info(f"   彿锔? Extracted keywords for {keyword_count} articles")


async def _run_scoring():
    """
    鎵撳垎浠诲姟 ?鎵归噺瀵规湭鎵撳垎囩珷杩涜 AI 璐ㄩ噺璇勪及

    娴佺▼?      1. 鏌ヨ quality_score IS NULL 鐨勬枃绔?      2. 鎸?SCORING_BATCH_SIZE 鍒嗘壒
      3. 姣忔壒閫佸叆 DeepSeek API 鎵撳垎
      4. 瑙ｆ瀽 JSON 缁撴灉屽啓鍏?quality_scores 琛?      5. 鏇存柊 articles 琛ㄧ殑璇勫垎鐩稿叧瀛楁

    濡傛灉 DEEPSEEK_API_KEY 鏈厤缃紝姝や换鍔￠潤榛樿烦杩囥€?    """
    async with async_session() as db:
        count = await score_articles(db)
        if count > 0:
            logger.info(f"鉁?Scored {count} articles")


async def _run_keyword_extraction():
    """
    鍏抽敭璇嶆彁鍙栦换鍔??鐙珛浜庤瘎鍒嗭紝涓烘湁鎽樿浣嗘棤鍏抽敭璇嶇殑囩珷鎻愬彇鍏抽敭璇?
    娴佺▼?      1. 鏌ヨ summary_cn IS NOT NULL AND keywords 涓虹┖ 鐨勬枃绔?      2. 鎸?KEYWORD_BATCH_SIZE 鍒嗘壒堥粯璁?80 绡囷級
      3. 閫佸叆 DeepSeek API 鎵归噺鎻愬彇鍏抽敭璇?      4. 閫氳繃 classify_by_keywords 鑷姩鍖归厤鍒嗙被
      5. 鍐欏叆 articles.keywords 鍜?articles.categories

    瑕嗙洊鏃ф枃绔狅細宸茶瘎鍒嗕絾鍏抽敭璇嶄负绌虹殑鍘嗗彶囩珷涔熶細琚彁鍙栥€?    """
    async with async_session() as db:
        count = await extract_keywords(db)
        if count > 0:
            logger.info(f"彿锔? Extracted keywords for {count} articles")


async def _run_daily_report():
    """
    鏃ユ姤浠诲姟 ?姣忓ぉ鏃╀笂 5 鐐圭敓鎴愭槰鏃ユ棩鎶?
    娴佺▼?      1. 鏌ヨ鏄ㄦ棩鎵€鏈?is_quality=true 鐨勬枃绔?      2. 鎸夊垎绫荤粍缁?      3. 閫佸叆 LLM 熸垚 Markdown 鏍煎紡鏃ユ姤
      4. 瀛樺叆 daily_reports 琛?      5. 濡傛灉 LLM 璋冪敤澶辫触岃嚜鍔ㄩ檷绾т负妯℃澘熸垚

    report_date: 鏄ㄥぉ堝 5 鏈?24 鏃?5:00 熸垚 5 鏈?23 鏃ョ殑鏃ユ姤?    """
    yesterday = date.today() - timedelta(days=1)
    logger.info(f"摪 Generating daily report for {yesterday.isoformat()}...")
    async with async_session() as db:
        report = await generate_daily_report(db, yesterday)

    # 椋炰功鍒嗗彂堝鏋滈厤缃簡 Webhook URL?    if report.article_count > 0:
        logger.info(
            f"鉁?Daily report: {report.article_count} quality articles for {yesterday.isoformat()}"
        )
        await send_daily_report(
            title=report.title,
            content=report.content,
            article_count=report.article_count,
        )
    else:
        # 璇婃柇淇℃伅氫负浠€涔堟棩鎶ヤ负绌?        from sqlalchemy import select, func
        from .models.article import Article
        async with async_session() as db2:
            total = (await db2.execute(select(func.count(Article.id)))).scalar() or 0
            scored = (await db2.execute(
                select(func.count(Article.id)).where(Article.quality_score.isnot(None))
            )).scalar() or 0
            quality = (await db2.execute(
                select(func.count(Article.id)).where(Article.is_quality == True)
            )).scalar() or 0
        logger.warning(
            f"鈿狅笍  Daily report empty for {yesterday.isoformat()}: "
            f"total={total}, scored={scored}, quality={quality}. "
            f"Check http://localhost:8000/api/v1/admin/diagnostics for details"
        )


async def _run_keyword_monitor():
    """
    鍏抽敭璇嶇洃鎺??鍒嗘瀽 other 鍒嗙被涓殑楂橀璇?
    鐩殑氬彂鐜版柊鍏存妧鏈湳璇紝鎻愮ず绠＄悊鍛樻槸鍚﹂渶瑕佹柊澧炲垎绫汇€?    鐩墠浠呰褰曟棩蹇楋紝V2 鍙€氳繃閭欢/椋炰功绛夋笭閬撴帹閫佸缓璁€?    """
    logger.info("搳 Monitoring 'other' category keywords...")
    suggestions = monitor_other_keywords()
    if suggestions:
        logger.info(f"鈿狅笍  Keyword suggestions for new categories: {suggestions}")
    else:
        logger.info("   No new category suggestions at this time.")


async def _run_cleanup():
    """
    v2 鏁版嵁娓呯悊浠诲姟 ?鎺у埗鏈湴瀛樺偍澧為暱

    姣忓ぉ鍑屾櫒 3:00 鎵ц?      1. 鍒犻櫎 7 澶╁墠鐨勯潪浼樿川囩珷坕s_quality=False?      2. 鍒犻櫎 14 澶╁墠浠嶆湭璇勫垎鐨勬枃绔狅紙鎵撳垎绠＄嚎鍙兘宸叉斁寮冿級
      3. 娓呯┖宸茶瘎鍒嗘枃绔犵殑 raw_content堣瘎鍒嗕笉渚濊禆姝ゅ瓧娈碉級
    """
    logger.info("Ч Running data cleanup...")
    async with async_session() as db:
        stats = await cleanup_non_quality_articles(db)
        total = sum(stats.values())
        if total > 0:
            logger.info(f"鉁?Cleanup done: {stats}")
        else:
            logger.info("   Nothing to clean up.")


# ======================== 璋冨害鍣ㄧ敓鍛藉懆鏈?========================

def start_scheduler():
    """
    鍚姩鎵€鏈夊畾鏃朵换鍔?
    鍦?FastAPI 搴旂敤鍚姩 (lifespan startup) 鏃惰皟ㄣ€?    replace_existing=True 纭繚閲嶅惎鏃朵笉浼氶噸澶嶆坊鍔犱换鍔°€?    """

    # ---- v2 閲囬泦氭瘡 2 灏忔椂 ----
    scheduler.add_job(
        _run_fetchers,
        IntervalTrigger(minutes=120),
        id="fetch_all",
        name="Fetch all sources",
        replace_existing=True,
    )

    # ---- 鍏抽敭璇嶆彁鍙栵細姣?10 鍒嗛挓 ----
    # 鐙珛浜庤瘎鍒嗭紝纭繚鎽樿熸垚鍚庡叧閿瘝灏藉揩鍙敤
    scheduler.add_job(
        _run_keyword_extraction,
        IntervalTrigger(minutes=10),
        id="extract_keywords",
        name="Extract keywords for articles without them",
        replace_existing=True,
    )

    # ---- 鎵撳垎氭瘡 15 鍒嗛挓 ----
    # 姣旈噰闆嗘洿棰戠箒岀‘淇濇枃绔犲叆搴撳悗灏藉揩琚墦鍒?    scheduler.add_job(
        _run_scoring,
        IntervalTrigger(minutes=15),
        id="score_articles",
        name="Score unscored articles",
        replace_existing=True,
    )

    # ---- 鏃ユ姤氭瘡澶╂棭涓?DAILY_REPORT_HOUR 鐐?(榛樿 5:00) ----
    scheduler.add_job(
        _run_daily_report,
        CronTrigger(hour=settings.DAILY_REPORT_HOUR, minute=0),
        id="daily_report",
        name="Generate daily report",
        replace_existing=True,
    )

    # ---- 鍏抽敭璇嶇洃鎺э細姣忓懆鏃ュ噷鏅?2:00 ----
    scheduler.add_job(
        _run_keyword_monitor,
        CronTrigger(day_of_week="sun", hour=2, minute=0),
        id="keyword_monitor",
        name="Monitor other category keywords",
        replace_existing=True,
    )

    # v2: 涓嶅啀瀹氭椂娓呯悊堜笉瀛?raw_content 鍚庡瓨鍌ㄥ彲鎺э紝鍏ㄩ噺淇濈暀?
    scheduler.start()
    logger.info(f"鉁?Scheduler started: fetch/2h, keywords/10min, score/15min, report@{settings.DAILY_REPORT_HOUR}:00 daily, keyword-monitor@Sun 2:00")


def stop_scheduler():
    """
    鍋滄瀹氭椂浠诲姟 ?鍦ㄥ簲ㄥ叧闂?(lifespan shutdown) 鏃惰皟?
    wait=False 琛ㄧず涓嶇瓑寰呮鍦ㄦ墽琛岀殑浠诲姟瀹屾垚堝彲鑳借€楁椂杈冮暱夛紝鐩存帴鍏抽棴銆?    """
    scheduler.shutdown(wait=False)
    logger.info("Scheduler stopped")
