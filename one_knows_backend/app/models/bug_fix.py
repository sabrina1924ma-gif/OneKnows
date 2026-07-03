"""
Bug 淇璁板綍妯″瀷 ?姣忔淇褰掓。涓€鏉¤褰?
ㄤ簬鍥㈤槦杩借釜鎵€鏈?bug 鐨勫彂鐜般€佸垎鏋愬拰淇杩囩▼銆?AI 鍙互鑷姩涓烘瘡鏉′慨澶嶇敓鎴愭憳瑕侊紝逛究澶嶇洏銆?"""

import uuid
from datetime import datetime

from sqlalchemy import String, Text, DateTime, Integer, func, Uuid, JSON
from sqlalchemy.orm import Mapped, mapped_column

from ..database import Base


class BugFix(Base):
    """Bug 淇璁板綍琛?""

    __tablename__ = "bug_fixes"

    # ---- 涓婚敭 ----
    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4,
        comment="淇璁板綍鍞竴 ID",
    )

    # ---- 鍩烘湰淇℃伅 ----
    title: Mapped[str] = mapped_column(
        String(500), nullable=False,
        comment="Bug 绠€瑕佹弿杩帮紙涓€鍙ヨ瘽姒傛嫭?,
    )
    severity: Mapped[str] = mapped_column(
        String(20), nullable=False, default="minor",
        comment="涓ラ噸绋嬪害: critical / major / minor",
    )
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default="open",
        comment="鐘舵€? open / in_progress / fixed / wontfix",
    )

    # ---- 璇︾粏鎻忚堪 ----
    description: Mapped[str | None] = mapped_column(
        Text, nullable=True,
        comment="鍘熷闂鎻忚堪堢敤鎴峰弽棣堟垨鏃ュ織杈撳嚭?,
    )
    root_cause: Mapped[str | None] = mapped_column(
        Text, nullable=True,
        comment="鏍瑰洜鍒嗘瀽",
    )
    fix_summary: Mapped[str | None] = mapped_column(
        Text, nullable=True,
        comment="AI 熸垚鐨勪慨澶嶆憳瑕侊紙鍖呭惈淇敼浜嗕粈涔堛€佷负浠€涔堣繖鏍蜂慨?,
    )
    solution: Mapped[str | None] = mapped_column(
        Text, nullable=True,
        comment="鍏蜂綋鐨勮В鍐虫柟妗堝拰淇敼姝ラ",
    )

    # ---- 鍏宠仈淇℃伅 ----
    files_changed: Mapped[list] = mapped_column(
        JSON, default=list,
        comment="淇敼杩囩殑囦欢鍒楄〃",
    )
    related_issue: Mapped[str | None] = mapped_column(
        String(500), nullable=True,
        comment="鍏宠仈鐨?Issue/PR 閾炬帴鎴栫紪鍙?,
    )
    fixed_by: Mapped[str | None] = mapped_column(
        String(100), nullable=True,
        comment="淇浜?,
    )

    # ---- 鏃堕棿鎴?----
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(),
        comment="鍙戠幇鏃堕棿",
    )
    fixed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True,
        comment="淇瀹屾垚鏃堕棿",
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(),
        comment="鏈€鍚庢洿版椂闂?,
    )
