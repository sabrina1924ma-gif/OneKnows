"""
v2 BugFix 鑷姩璁板綍鏈嶅姟 ?渚涚郴缁熸垨 Claude 鑷姩鍒涘缓 Bug 淇璁板綍

BugFixAdmin 宸茬ㄦ墜鍔ㄥ鍒犳敼屾墍鏈夎褰曢€氳繃姝ゆ湇鍔¤嚜鍔ㄧ敓鎴愩€?
浣跨敤瑰紡?  from .services.bugfix_service import record_bug_fix
  await record_bug_fix(
      title="淇囩珷绠＄悊椤?500 閿欒",
      severity="major",
      description="GET /admin/article/list 杩斿洖 500",
      root_cause="list_query 瀹氫箟涓?@property 鑰?SQLAdmin 鏈熸湜规硶",
      fix_summary="灏?list_query 浠?property 鏀逛负鏅€氭柟娉曪紝鎺ユ敹 request 鍙傛暟",
      solution="鍘绘帀 @property宭ist_query(self, request) 鐩存帴浣跨敤 request 鍙傛暟",
      files_changed=["app/admin.py"],
      fixed_by="Claude (Cowork)",
  )
"""

import logging
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from ..database import async_session
from ..models.bug_fix import BugFix

logger = logging.getLogger(__name__)


async def record_bug_fix(
    title: str,
    severity: str = "minor",
    description: str = "",
    root_cause: str = "",
    fix_summary: str = "",
    solution: str = "",
    files_changed: list[str] | None = None,
    related_issue: str = "",
    fixed_by: str = "Claude (Cowork)",
    status: str = "fixed",
) -> BugFix:
    """
    鑷姩鍒涘缓涓€鏉?Bug 淇璁板綍銆?
    鍙傛暟?      title: Bug 绠€杩帮紙蹇呭～?      severity: critical / major / minor
      description: 鍘熷闂鎻忚堪
      root_cause: 鏍瑰洜鍒嗘瀽
      fix_summary: 淇鎽樿
      solution: 瑙ｅ喅规姝ラ
      files_changed: 娑夊強鐨勬枃浠跺垪琛?      related_issue: 鍏宠仈 Issue/PR 閾炬帴
      fixed_by: 淇浜?      status: 淇鐘舵€侊紙榛樿 fixed?    """
    async with async_session() as db:
        bug = BugFix(
            title=title,
            severity=severity,
            status=status,
            description=description,
            root_cause=root_cause,
            fix_summary=fix_summary,
            solution=solution,
            files_changed=files_changed or [],
            related_issue=related_issue,
            fixed_by=fixed_by,
            fixed_at=datetime.now(timezone.utc) if status == "fixed" else None,
        )
        db.add(bug)
        await db.commit()
        await db.refresh(bug)
        logger.info(f"悰 BugFix recorded: [{severity}] {title}")
        return bug
