from sqladmin import Admin, ModelView
from sqladmin.authentication import AuthenticationBackend
from starlette.requests import Request

from .config import settings
from .database import engine
from .models.article import Article, QualityScore
from .models.bug_fix import BugFix
from .models.daily_report import DailyReport
from .models.source import Source
from .models.system_config import SystemConfig
from .models.user import Bookmark, User


class AdminAuth(AuthenticationBackend):
    async def login(self, request: Request) -> bool:
        form = await request.form()
        if form.get("username") == settings.ADMIN_USERNAME and form.get("password") == settings.ADMIN_PASSWORD:
            request.session["token"] = "authenticated"
            return True
        return False

    async def logout(self, request: Request) -> bool:
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        return request.session.get("token") == "authenticated"


class SourceAdmin(ModelView, model=Source):
    column_list = [Source.name, Source.slug, Source.type, Source.enabled, Source.last_crawled_at]


class ArticleAdmin(ModelView, model=Article):
    column_list = [Article.title, Article.source, Article.quality_score, Article.is_quality, Article.published_at]
    can_create = False
    can_edit = False


class QualityScoreAdmin(ModelView, model=QualityScore):
    column_list = [QualityScore.article_id, QualityScore.total_score, QualityScore.scored_at]


class UserAdmin(ModelView, model=User):
    column_list = [User.username, User.email, User.is_active, User.created_at]


class BookmarkAdmin(ModelView, model=Bookmark):
    column_list = [Bookmark.user_id, Bookmark.article_id, Bookmark.created_at]


class DailyReportAdmin(ModelView, model=DailyReport):
    column_list = [DailyReport.report_date, DailyReport.title, DailyReport.article_count, DailyReport.generated_at]


class BugFixAdmin(ModelView, model=BugFix):
    column_list = [BugFix.title, BugFix.status, BugFix.severity, BugFix.created_at]


class SystemConfigAdmin(ModelView, model=SystemConfig):
    column_list = [SystemConfig.key, SystemConfig.value, SystemConfig.updated_at]


def setup_admin(app):
    admin = Admin(app, engine, authentication_backend=AdminAuth(secret_key="one-knows-admin"))
    for view in [
        SourceAdmin,
        ArticleAdmin,
        QualityScoreAdmin,
        UserAdmin,
        BookmarkAdmin,
        DailyReportAdmin,
        BugFixAdmin,
        SystemConfigAdmin,
    ]:
        admin.add_view(view)
    return admin
