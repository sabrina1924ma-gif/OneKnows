"""
ㄦ埛涓庢敹钘忔ā鍨?
V1 鐘舵€侊細绠€鍖栧鐞嗭紝浣跨敤纭紪鐮佺殑榛樿ㄦ埛 ID?0000000-0000-0000-0000-000000000001夈€?鏃犻渶娉ㄥ唽/鐧诲綍屾墍鏈夋敹钘忔搷浣滅粦瀹氬埌姝ら粯璁ょ敤鎴枫€?V2 璁″垝氭帴鍏?JWT 璁よ瘉屽疄鐜扮湡姝ｇ殑澶氱敤鎴锋敮鎸併€?"""

import uuid
from datetime import datetime
from sqlalchemy import String, Boolean, DateTime, ForeignKey, func, Uuid
from sqlalchemy.orm import Mapped, mapped_column
from ..database import Base


class User(Base):
    """
    ㄦ埛琛??V1 浠呮湁涓€鏉￠粯璁ょ敤鎴疯褰?
    涓轰粈涔?V1 灏卞缓琛紵
      - 棰勭暀澶氱鎴峰瓧娈碉紝閬垮厤鏃ュ悗鏁版嵁杩佺Щ
      - 鏀惰棌绛夊姛鑳介渶瑕?user_id 澶栭敭
    """

    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4,
        comment="ㄦ埛鍞竴 ID"
    )
    username: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False,
        comment="ㄦ埛鍚?
    )
    email: Mapped[str | None] = mapped_column(
        String(200),
        comment="閭圴2 ㄤ簬閭欢鎺ㄩ€佹棩鎶ワ級"
    )
    password_hash: Mapped[str] = mapped_column(
        String(255), nullable=False,
        comment="瀵嗙爜鍝堝笇圴1 鍗犱綅孷2 鎺ュ叆 bcrypt?
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True,
        comment="鏄惁鍚敤"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(),
        comment="娉ㄥ唽鏃堕棿"
    )


class Bookmark(Base):
    """
    鏀惰棌琛??ㄦ埛-囩珷 澶氬澶氬叧鑱?
    閫氳繃 unique(user_id, article_id) 闃叉閲嶅鏀惰棌銆?    """

    __tablename__ = "bookmarks"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4,
        comment="鏀惰棌璁板綍 ID"
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="CASCADE"),
        comment="ㄦ埛 ID"
    )
    article_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("articles.id", ondelete="CASCADE"),
        comment="囩珷 ID"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(),
        comment="鏀惰棌鏃堕棿"
    )
