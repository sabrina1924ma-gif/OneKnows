import logging
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api import admin_actions, articles, bookmarks, creator_rag, reports, sources, stats
from .config import settings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stdout,
    force=True,
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    from . import fetchers  # noqa: F401
    from .database import init_db
    from .services.config_service import refresh_cache

    await init_db()
    await refresh_cache()
    logger.info("Started %s v%s", settings.APP_NAME, settings.APP_VERSION)
    yield
    logger.info("Stopped %s", settings.APP_NAME)


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Personal creator knowledge Q&A platform.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(articles.router)
app.include_router(sources.router)
app.include_router(reports.router)
app.include_router(bookmarks.router)
app.include_router(stats.router)
app.include_router(admin_actions.router)
app.include_router(creator_rag.router)

try:
    from .admin import setup_admin

    setup_admin(app)
except Exception as exc:
    logger.warning("SQLAdmin setup skipped: %s", exc)


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "version": settings.APP_VERSION}
