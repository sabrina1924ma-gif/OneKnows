from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "OneKnows"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True

    DATABASE_URL: str = "postgresql+asyncpg://one_knows:one_knows@localhost:5432/one_knows"
    DATABASE_URL_SYNC: str = "postgresql+psycopg2://one_knows:one_knows@localhost:5432/one_knows"
    USE_SQLITE: bool = False
    SQLITE_PATH: str = "one_knows.db"

    DEEPSEEK_API_KEY: Optional[str] = None
    DEEPSEEK_BASE_URL: str = "https://api.deepseek.com/v1"
    DEEPSEEK_MODEL: str = "deepseek-chat"
    GITHUB_TOKEN: Optional[str] = None

    QUALITY_THRESHOLD: int = 20
    SCORING_BATCH_SIZE: int = 50

    DAILY_REPORT_HOUR: int = 5
    DAILY_REPORT_TIMEZONE: str = "Asia/Shanghai"

    DEFAULT_CRAWL_INTERVAL: int = 1800
    CRAWLER_USER_AGENT: str = "OneKnows/0.1.0 (Personal Knowledge Base)"
    MAX_ARTICLES_PER_CRAWL: int = 30

    FEISHU_WEBHOOK_URL: Optional[str] = None

    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD: str = "oneknows2026"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
