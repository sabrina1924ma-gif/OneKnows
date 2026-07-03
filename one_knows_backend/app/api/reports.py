from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models.daily_report import DailyReport
from ..schemas import DailyReportOut

router = APIRouter(prefix="/api/v1/daily-reports", tags=["reports"])


@router.get("/latest", response_model=DailyReportOut)
async def get_latest_report(db: AsyncSession = Depends(get_db)):
    query = (
        select(DailyReport)
        .order_by(DailyReport.report_date.desc())
        .limit(1)
    )
    result = await db.execute(query)
    report = result.scalar_one_or_none()

    if not report:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="No daily report available yet")

    return DailyReportOut(
        id=report.id,
        report_date=report.report_date.isoformat(),
        title=report.title,
        content=report.content,
        article_count=report.article_count,
        generated_at=report.generated_at,
    )


@router.get("", response_model=list[DailyReportOut])
async def list_reports(
    limit: int = Query(30, ge=1, le=90, description="杩斿洖鏈€杩?N 澶╃殑鏃ユ姤"),
    db: AsyncSession = Depends(get_db),
):
    query = (
        select(DailyReport)
        .order_by(DailyReport.report_date.desc())
        .limit(limit)
    )
    result = await db.execute(query)
    reports = result.scalars().all()

    return [
        DailyReportOut(
            id=r.id,
            report_date=r.report_date.isoformat(),
            title=r.title,
            content=r.content,
            article_count=r.article_count,
            generated_at=r.generated_at,
        )
        for r in reports
    ]


@router.get("/{report_date}", response_model=DailyReportOut)
async def get_report_by_date(
    report_date: str,  # YYYY-MM-DD
    db: AsyncSession = Depends(get_db),
):
    from fastapi import HTTPException

    try:
        d = date.fromisoformat(report_date)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format, use YYYY-MM-DD")

    result = await db.execute(
        select(DailyReport).where(DailyReport.report_date == d)
    )
    report = result.scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found for this date")

    return DailyReportOut(
        id=report.id,
        report_date=report.report_date.isoformat(),
        title=report.title,
        content=report.content,
        article_count=report.article_count,
        generated_at=report.generated_at,
    )


@router.delete("", status_code=200)
async def delete_all_reports(db: AsyncSession = Depends(get_db)):
    """鍒犻櫎鎵€鏈夋棩鎶ワ紙ㄤ簬閲嶆柊熸垚?""
    from sqlalchemy import delete
    result = await db.execute(delete(DailyReport))
    await db.commit()
    return {"ok": True, "deleted": result.rowcount, "message": f"宸插垹闄?{result.rowcount} 鏉℃棩鎶?}


@router.post("/generate", response_model=DailyReportOut)
async def generate_report(
    target_date: str | None = Query(None, description="鐩爣鏃ユ湡 YYYY-MM-DD岄粯璁ゆ槰澶?),
    db: AsyncSession = Depends(get_db),
):
    """鎵嬪姩瑙﹀彂鏃ユ姤熸垚"""
    from ..services.report_service import generate_daily_report

    if target_date:
        try:
            d = date.fromisoformat(target_date)
        except ValueError:
            from fastapi import HTTPException
            raise HTTPException(status_code=400, detail="Invalid date format")
    else:
        from datetime import timedelta
        d = date.today() - timedelta(days=1)

    report = await generate_daily_report(db, d)

    return DailyReportOut(
        id=report.id,
        report_date=report.report_date.isoformat(),
        title=report.title,
        content=report.content,
        article_count=report.article_count,
        generated_at=report.generated_at,
    )
