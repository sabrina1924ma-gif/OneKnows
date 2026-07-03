"""
v2 绯荤粺閰嶇疆妯″瀷 ?鍏佽鍦ㄧ鐞嗗悗鍙板姩鎬佷慨鏀硅繍琛屾椂鍙傛暟

涓?config.py 鐨勫叧绯伙細
  - config.py / .env氶潤鎬侀厤缃紙鏁版嵁搴撹繛鎺ャ€佸垵濮嬮粯璁ゅ€硷級
  - SystemConfig 琛細鍔ㄦ€侀厤缃紙閫氳繃 /admin 淇敼岃鐩?.env 榛樿鍊硷級

ConfigService 璐熻矗鍚堝苟涓よ€咃紙DB 浼樺厛?env 鍏滃簳夈€?"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import String, Text, DateTime, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from ..database import Base


class SystemConfig(Base):
    """杩愯鏃堕厤缃??key-value 瀛樺偍"""

    __tablename__ = "system_configs"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4,
    )
    key: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False, index=True,
    )
    value: Mapped[str | None] = mapped_column(
        Text, nullable=True,
    )
    description: Mapped[str | None] = mapped_column(
        String(500), nullable=True,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    def __repr__(self):
        return f"<SystemConfig {self.key}={self.value}>"
