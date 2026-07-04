from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models.daily_report import DailyReport
from ..schemas import DailyReportOut

router = APIRouter(prefix="/api/v1/daily-reports", tags=["reports"])


def _out(report: DailyReport) -> DailyReportOut:
    return DailyReportOut(
        id=report.id,
        report_date=report.report_date.isoformat(),
        title=report.title,
        content=report.content,
        article_count=report.article_count,
        generated_at=report.generated_at,
    )


@router.get("/latest", response_model=DailyReportOut)
async def get_latest_report(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(DailyReport).order_by(DailyReport.report_date.desc()).limit(1))
    report = result.scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=404, detail="No daily report available yet")
    return _out(report)


@router.get("", response_model=list[DailyReportOut])
async def list_reports(limit: int = Query(30, ge=1, le=90), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(DailyReport).order_by(DailyReport.report_date.desc()).limit(limit))
    return [_out(report) for report in result.scalars().all()]


@router.get("/{report_date}", response_model=DailyReportOut)
async def get_report_by_date(report_date: str, db: AsyncSession = Depends(get_db)):
    try:
        target = date.fromisoformat(report_date)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid date format, use YYYY-MM-DD") from exc
    result = await db.execute(select(DailyReport).where(DailyReport.report_date == target))
    report = result.scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found for this date")
    return _out(report)


@router.delete("", status_code=200)
async def delete_all_reports(db: AsyncSession = Depends(get_db)):
    result = await db.execute(delete(DailyReport))
    await db.commit()
    return {"ok": True, "deleted": result.rowcount or 0}


@router.post("/generate", response_model=DailyReportOut)
async def generate_report(
    target_date: str | None = Query(None, description="Target date, YYYY-MM-DD"),
    db: AsyncSession = Depends(get_db),
):
    from ..services.report_service import generate_daily_report

    if target_date:
        try:
            report_date = date.fromisoformat(target_date)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail="Invalid date format") from exc
    else:
        report_date = date.today() - timedelta(days=1)
    return _out(await generate_daily_report(db, report_date))
