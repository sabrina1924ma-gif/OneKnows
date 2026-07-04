from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.article import Article
from ..models.daily_report import DailyReport


async def generate_daily_report(db: AsyncSession, target_date: date | None = None) -> DailyReport:
    report_date = target_date or date.today() - timedelta(days=1)
    result = await db.execute(
        select(Article)
        .where(Article.is_quality == True)
        .order_by(Article.published_at.desc().nullslast())
        .limit(20)
    )
    articles = result.scalars().all()

    lines = [f"# OneKnows Daily Report - {report_date.isoformat()}", ""]
    for article in articles:
        summary = article.summary_cn or article.summary or article.title
        lines.append(f"- [{article.title}]({article.url})")
        if summary:
            lines.append(f"  {summary}")

    report = DailyReport(
        report_date=report_date,
        title=f"OneKnows Daily Report {report_date.isoformat()}",
        content="\n".join(lines),
        article_count=len(articles),
    )
    db.add(report)
    await db.commit()
    await db.refresh(report)
    return report
