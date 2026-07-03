"""
鏃ユ姤妯″瀷 ?AI 熸垚鐨勫唴瀹圭紦瀛?
姣忓ぉ鍑屾櫒 5 鐐癸紝绯荤粺鑷姩璋冪敤 LLM 姹囨€绘槰鏃ラ珮璐ㄩ噺囩珷岀敓鎴?Markdown 鏍煎紡鏃ユ姤銆?鏃ユ姤熸垚鍚庡瓨鍌ㄥ湪姝よ〃屽墠绔洿鎺ヨ鍙栫紦瀛橈紝鏃犻渶瀹炴椂璋冪敤 LLM銆?
unique(report_date) 纭繚姣忓ぉ鍙湁涓€浠芥棩鎶ワ紙閲嶆柊熸垚鏃惰鐩栨洿帮級銆?"""

import uuid
from datetime import date, datetime
from sqlalchemy import String, Integer, Date, DateTime, Text, func, Uuid
from sqlalchemy.orm import Mapped, mapped_column
from ..database import Base


class DailyReport(Base):
    """鏃ユ姤琛?""

    __tablename__ = "daily_reports"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4,
        comment="鏃ユ姤鍞竴 ID"
    )
    report_date: Mapped[date] = mapped_column(
        Date, unique=True, nullable=False,
        comment="鏃ユ姤鏃ユ湡堝 2026-05-24?
    )
    title: Mapped[str] = mapped_column(
        Text, nullable=False,
        comment="鏃ユ姤鏍囬屽 'AI 璧勮鏃ユ姤 ?2026-05-24'"
    )
    content: Mapped[str] = mapped_column(
        Text, nullable=False,
        comment="鏃ユ姤姝ｆ枃圡arkdown 鏍煎紡夛紝鍓嶇?marked 搴撴覆鏌?
    )
    article_count: Mapped[int] = mapped_column(
        Integer, default=0,
        comment="褰撴棩鏀跺綍鐨勯珮璐ㄩ噺囩珷鏁?
    )
    generated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(),
        comment="鏃ユ姤熸垚鏃堕棿"
    )
