"""
淇℃伅婧愭ā鍨??瀹氫箟鏁版嵁浠庡摢閲屾潵

姣忎釜淇℃伅婧愶紙GitHub銆丠uggingFace銆丷eddit 绛夛級鍦ㄦ暟鎹簱涓兘鏈変竴鏉¤褰曘€?sources.yaml 涓殑閰嶇疆閫氳繃 seed.py 鑴氭湰瀵煎叆鍒版琛ㄣ€?
config JSON 瀛楁绀轰緥?  {
    "subreddits": ["MachineLearning", "LocalLLaMA"],
    "topics": ["ai", "llm"],
    "limit": 25
  }
"""

import uuid
from datetime import datetime
from sqlalchemy import String, Boolean, Integer, DateTime, Text, func, Uuid, JSON
from sqlalchemy.orm import Mapped, mapped_column
from ..database import Base


class Source(Base):
    """淇℃伅婧愯〃"""

    __tablename__ = "sources"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4,
        comment="淇℃伅婧愬敮涓€ ID"
    )
    name: Mapped[str] = mapped_column(
        String(100), nullable=False,
        comment="鏄剧ず鍚嶇О屽 'GitHub Trending'"
    )
    slug: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False,
        comment="鍞竴鏍囪瘑绗︼紝濡?'github'岀敤浜?API 绛涢€夊拰 Fetcher 鏄犲皠"
    )
    type: Mapped[str] = mapped_column(
        String(20), nullable=False,
        comment="閲囬泦绫诲瀷歛pi堣皟?HTTP API夈€乺ss堣В鏋?RSS夈€乭tml堣В鏋愮綉椤碉級銆乥rowser堟祻瑙堝櫒鑷姩鍖栵紝V2?
    )
    url: Mapped[str] = mapped_column(
        Text, nullable=False,
        comment="閲囬泦鐩爣鐨勫熀纭€ URL"
    )
    config: Mapped[dict] = mapped_column(
        JSON, default=dict,
        comment="閲囬泦鍣ㄨ嚜瀹氫箟閰嶇疆圝SON 鏍煎紡夛紝濡傚瓙鐗堝潡鍒楄〃銆佹爣绛惧垪琛ㄣ€侀噰闆嗘暟閲忕瓑"
    )
    enabled: Mapped[bool] = mapped_column(
        Boolean, default=True,
        comment="鏄惁鍚敤閲囬泦堝彲鍦ㄨ缃〉闈㈠紑鍏筹級"
    )
    crawl_interval: Mapped[int] = mapped_column(
        Integer, default=1800,
        comment="閲囬泦闂撮殧堢夛紝榛樿 1800 = 30 鍒嗛挓"
    )
    last_crawled_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        comment="鏈€鍚庝竴娆￠噰闆嗘椂闂?
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(),
        comment="鍒涘缓鏃堕棿"
    )

    def __repr__(self) -> str:
        return f"{self.name} ({self.slug})"
