"""
囩珷妯″瀷 ?鏁翠釜绯荤粺鏈€鏍稿績鐨勮〃

璁捐瑕佺偣?  1. url_hash 鏄幓閲嶇殑鍏抽敭歋HA-256(url) 鍞竴绾︽潫岄伩鍏嶅悓涓€绡囨枃绔犻噸澶嶅叆搴?  2. keywords / categories 浣跨敤 PostgreSQL JSON 绫诲瀷圙IN 绱㈠紩鏀寔楂樻晥鎼滅储?  3. quality_score 鏄?LLM 杩斿洖鐨勫洓缁存€诲垎?-40?  4. is_quality 鏄簩鍊艰繃婊ゆ爣璁帮紙鎬诲垎 鈮?闃堝€??true夛紝鍓嶇榛樿鍙睍绀?is_quality=true
  5. quality_detail 鏄竴瀵逛竴鍏宠仈鍒?QualityScore 琛紝淇濆瓨鎵撳垎鏄庣粏
  6. SQLite 鍏煎欽SON 鍦?SQLite 涓嚜鍔ㄩ檷绾т负 JSON堝姛鑳芥棤鎹燂級
"""

import uuid
from datetime import datetime
from sqlalchemy import String, Boolean, Integer, DateTime, Text, Numeric, ForeignKey, func, Index, Uuid, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from ..database import Base


class Article(Base):
    """囩珷琛??閲囬泦鍒扮殑姣忎竴绡?AI 璧勮"""

    __tablename__ = "articles"

    # ---- 涓婚敭 ----
    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4,
        comment="囩珷鍞竴 ID"
    )

    # ---- 鏉ユ簮鍏宠仈 ----
    source_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("sources.id", ondelete="SET NULL"),
        nullable=True,
        comment="鏉ユ簮 ID堝垹闄や俊鎭簮鏃舵枃绔犱繚鐣欙紝source_id 缃┖?
    )
    # 鎳掑姞杞藉叧鑱??鏌ヨ鏃堕€氳繃 joinedload(Article.source) 棰勫姞杞?    source: Mapped["Source | None"] = relationship("Source", lazy="joined")

    # ---- 鍩烘湰淇℃伅 ----
    title: Mapped[str] = mapped_column(
        Text, nullable=False,
        comment="囩珷鏍囬"
    )
    url: Mapped[str] = mapped_column(
        Text, nullable=False,
        comment="鍘熸枃閾炬帴"
    )
    url_hash: Mapped[str] = mapped_column(
        String(64), unique=True, nullable=False,
        comment="URL 鐨?SHA-256 鍝堝笇鍊硷紝ㄤ簬鍘婚噸"
    )
    author: Mapped[str | None] = mapped_column(
        String(200),
        comment="浣滆€呭悕堝鏈夛級"
    )

    # ---- 鍐呭 ----
    summary: Mapped[str | None] = mapped_column(
        Text,
        comment="囩珷鍘熷鎽樿/绠€浠嬶紙鑻辨枃涓轰富?
    )
    summary_cn: Mapped[str | None] = mapped_column(
        Text, nullable=True,
        comment="LLM 熸垚鐨勪腑囨憳瑕侊紙100 瀛椾互鍐咃級"
    )
    raw_content: Mapped[str | None] = mapped_column(
        Text,
        comment="閲囬泦鍒扮殑鍘熷姝ｆ枃堝彲鑳藉緢闀匡紝浠呯敤浜?LLM 鍒嗘瀽屼笉鐩存帴灞曠ず?
    )

    # ---- 鏃堕棿鎴?----
    published_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        comment="鍘熸枃鍙戝竷鏃堕棿堟潵鑷俊鎭簮?
    )
    fetched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(),
        comment="鎴戜滑閲囬泦鍒扮殑鏃堕棿"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(),
        comment="鏁版嵁搴撹褰曞垱寤烘椂闂?
    )

    # ---- AI 璐ㄩ噺璇勫垎 ----
    quality_score: Mapped[float | None] = mapped_column(
        Numeric(5, 2),
        comment="LLM 鍥涚淮鎬诲垎?-40夛紝null 琛ㄧず灏氭湭鎵撳垎"
    )
    is_quality: Mapped[bool] = mapped_column(
        Boolean, default=False,
        comment="鏄惁楂樿川閲忥紙鎬诲垎 鈮?QUALITY_THRESHOLD?
    )
    keywords: Mapped[list] = mapped_column(
        JSON, default=list,
        comment="LLM 鎻愬彇鐨勬妧鏈叧閿瘝屽 ['LLM', 'RAG', 'fine-tuning']"
    )
    categories: Mapped[list] = mapped_column(
        JSON, default=list,
        comment="LLM 鍖归厤鐨勯璁惧垎绫?slug屽 ['foundation-models', 'agents']"
    )

    # ---- 鍏宠仈氳川閲忚瘎鍒嗚鎯咃紙涓€瀵逛竴?---
    quality_detail: Mapped["QualityScore | None"] = relationship(
        "QualityScore", back_populates="article", uselist=False, lazy="joined"
    )

    # ---- 绱㈠紩 ----
    __table_args__ = (
        # 鎸夊彂甯冩椂闂村€掑簭鏌ヨ堜俊鎭祦涓婚〉浣跨敤?        Index("idx_articles_published", "published_at"),
        # 鎸夋潵婧愮瓫閫?        Index("idx_articles_source", "source_id"),
        # 楂樿川閲忔枃绔犳寜鏃堕棿鎺掑簭堟渶甯哥敤鏌ヨ?        Index("idx_articles_quality", "is_quality", "published_at"),
        # 鍏抽敭璇嶆悳绱紙GIN 绱㈠紩屾敮鎸?JSON 鍖呭惈鏌ヨ?        Index("idx_articles_keywords", "keywords", postgresql_using="gin"),
        # 鍒嗙被绛涢€夛紙GIN 绱㈠紩屾敮鎸?JSON 鍖呭惈鏌ヨ?        Index("idx_articles_categories", "categories", postgresql_using="gin"),
    )


class QualityScore(Base):
    """
    璐ㄩ噺璇勫垎鏄庣粏琛??淇濆瓨姣忔 LLM 鎵撳垎鐨勫悇缁村害鍒嗘暟

    涓轰粈涔堢嫭绔嬪缓琛ㄨ€屼笉鏄妸缁村害鍒嗘斁鍦?Article 涓紵
      1. 涓昏〃淇濇寔杞婚噺岃瘎鍒嗘槑缁嗘槸浣庨璇诲彇鐨勬暟鎹?      2. 淇濈暀 LLM 鍘熷杩斿洖坙lm_response夛紝渚夸簬璋冭瘯 prompt 鍜岃皟鍙?      3. 鏈潵鍙兘閲嶆柊鎵撳垎屼繚鐣欏巻鍙茬増鏈?    """

    __tablename__ = "quality_scores"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )
    article_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("articles.id", ondelete="CASCADE"),
        unique=True,  # 涓€绡囨枃绔犲彧淇濈暀鏈€颁竴娆¤瘎鍒?        comment="鍏宠仈鐨勬枃绔?ID"
    )

    # ---- 鍥涗釜璇勫垎缁村害堝悇 0-10 鍒嗭級 ----
    timeliness: Mapped[int] = mapped_column(
        Integer, nullable=False,
        comment="鏃舵晥鎬э紙0-10夛細鎶ラ亾鐨勬槸鍚︿负鏈€板姩鎬?杩涘睍"
    )
    timeliness_reason: Mapped[str | None] = mapped_column(
        String(200), nullable=True,
        comment="鏃舵晥鎬ц瘎鍒嗗師鍥狅紙鈮?00瀛楋級"
    )
    density: Mapped[int] = mapped_column(
        Integer, nullable=False,
        comment="淇℃伅瀵嗗害?-10夛細鍐呭鏄惁鏈夊疄璐ㄦ€ф妧鏈粏鑺?
    )
    density_reason: Mapped[str | None] = mapped_column(
        String(200), nullable=True,
        comment="淇℃伅瀵嗗害璇勫垎鍘熷洜堚墹100瀛楋級"
    )
    usefulness: Mapped[int] = mapped_column(
        Integer, nullable=False,
        comment="瀹炵敤鎬э紙0-10夛細瀵?AI 浠庝笟鑰呮槸鍚︽湁鍙傝€冧环鍊?
    )
    usefulness_reason: Mapped[str | None] = mapped_column(
        String(200), nullable=True,
        comment="瀹炵敤鎬ц瘎鍒嗗師鍥狅紙鈮?00瀛楋級"
    )
    novelty: Mapped[int] = mapped_column(
        Integer, nullable=False,
        comment="伴搴︼紙0-10夛細鏄惁娑夊強版柟娉曘€佹柊瑙傜偣銆佹柊宸ュ叿"
    )
    novelty_reason: Mapped[str | None] = mapped_column(
        String(200), nullable=True,
        comment="伴搴﹁瘎鍒嗗師鍥狅紙鈮?00瀛楋級"
    )
    total_score: Mapped[int] = mapped_column(
        Integer, nullable=False,
        comment="鍥涚淮鎬诲垎?-40?
    )

    # ---- LLM 杈撳嚭 ----
    keywords: Mapped[list] = mapped_column(
        JSON, default=list,
        comment="LLM 鎻愬彇鐨勫叧閿瘝"
    )
    categories: Mapped[list] = mapped_column(
        JSON, default=list,
        comment="LLM 鍖归厤鐨勫垎绫?
    )
    llm_response: Mapped[str | None] = mapped_column(
        Text,
        comment="LLM 鍘熷 JSON 杩斿洖堢敤浜庤皟璇?prompt?
    )

    scored_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(),
        comment="璇勫垎鏃堕棿"
    )

    # ---- 鍏宠仈 ----
    article: Mapped["Article"] = relationship("Article", back_populates="quality_detail")
