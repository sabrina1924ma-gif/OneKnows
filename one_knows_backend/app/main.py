"""
OneKnows ?FastAPI 搴旂敤鍏ュ彛

鍚姩鍛戒护?  uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

璁块棶?  绠＄悊鍚庡彴:    http://localhost:8000/admin
  鎺у埗闈㈡澘:    http://localhost:8000/api/v1/admin/panel
  API 鎺ュ彛:    http://localhost:8000/api/v1/
  Swagger 囨。: http://localhost:8000/docs
"""

import logging
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .api import articles, sources, reports, bookmarks, stats, admin_actions, creator_rag

# 鈹€鈹€ 鏃ュ織氱‘淇?uvicorn reload 瀛愯繘绋嬩篃鑳界湅鍒?鈹€鈹€
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stdout,
    force=True,  # 瑕嗙洊宸叉湁 handler寀vicorn reload 妯″紡涓嬪繀闇€
)
logger = logging.getLogger(__name__)


# 鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺?# FastAPI 搴旂敤
# 鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺?
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI 楂樿川閲忚祫璁仛鍚堢珯 ?澶氭簮閲囬泦 + LLM 璐ㄩ噺鎵撳垎 + 淇℃伅娴?鏃ユ姤灞曠ず",
)

# 鈹€鈹€ CORS 鈹€鈹€
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 鈹€鈹€ API 璺敱 鈹€鈹€
app.include_router(articles.router)      # /api/v1/articles
app.include_router(sources.router)       # /api/v1/sources
app.include_router(reports.router)       # /api/v1/daily-reports
app.include_router(bookmarks.router)     # /api/v1/bookmarks
app.include_router(stats.router)         # /api/v1/stats
app.include_router(admin_actions.router) # /api/v1/admin
app.include_router(creator_rag.router)   # /api/v1/knowledge-bases


# 鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺?# SQLAdmin 绠＄悊鍚庡彴 ?蹇呴』鍦ㄦā鍧楃骇鍒敞鍐?# 鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺?
from .admin import setup_admin
setup_admin(app)
logger.info("SQLAdmin registered at /admin")


# 鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺?# 搴旂敤熷懡鍛ㄦ湡
# 鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺?
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: 寤鸿〃 ?娉ㄥ唽閲囬泦鍣??鍚姩璋冨害鍣??绔嬪埢鎵撳垎"""

    logger.info(f"鈻?Starting {settings.APP_NAME} v{settings.APP_VERSION}")

    # 寤鸿〃 + 琛ュ垪
    from .database import init_db
    await init_db()
    logger.info("   鉁?Database tables ensured")

    # v2: 鍔犺浇鍔ㄦ€侀厤缃紦瀛橈紙DB ?鍐呭瓨?    from .services.config_service import refresh_cache
    await refresh_cache()
    logger.info("   鉁?Config cache refreshed")

    # 瀵煎叆閲囬泦鍣??瑙﹀彂 register_fetcher() 娉ㄥ唽
    from . import fetchers  # noqa: F401
    logger.info("   鉁?Fetchers registered")

    # 鍚姩瀹氭椂璋冨害
    from .scheduler import start_scheduler, stop_scheduler, _run_scoring
    start_scheduler()
    logger.info("   鉁?Scheduler started")

    # 绔嬪埢熸垚涓枃鎽樿涓€娆★紙濡傛灉鏈夋湭熸垚鐨勬枃绔狅級
    from .database import async_session
    from .services.summary_service import generate_chinese_summaries
    from .services.keyword_service import extract_keywords
    try:
        async with async_session() as db:
            summary_count = await generate_chinese_summaries(db)
            if summary_count > 0:
                logger.info(f"   鉁?Initial summaries generated: {summary_count} articles")

            # 鎽樿熸垚鍚庣珛鍗虫彁鍙栧叧閿瘝
            keyword_count = await extract_keywords(db)
            if keyword_count > 0:
                logger.info(f"   鉁?Initial keywords extracted: {keyword_count} articles")
    except Exception as e:
        logger.error(f"   鉁?Initial summary/keyword generation failed: {e}")

    # 绔嬪埢鎵撳垎涓€娆?    try:
        await _run_scoring()
        logger.info("   鉁?Initial scoring completed")
    except Exception as e:
        logger.error(f"   鉁?Initial scoring failed: {e}")

    logger.info("   挕 鎺у埗闈㈡澘: http://localhost:8000/api/v1/admin/panel")

    yield  # 鈹€鈹€ 搴旂敤杩愯涓?鈹€鈹€

    stop_scheduler()
    logger.info(f"鈼€ {settings.APP_NAME} shut down")


app.router.lifespan_context = lifespan


# 鈹€鈹€ 鍋ュ悍妫€鏌?鈹€鈹€
@app.get("/api/health")
async def health_check():
    return {"status": "ok", "version": settings.APP_VERSION}
