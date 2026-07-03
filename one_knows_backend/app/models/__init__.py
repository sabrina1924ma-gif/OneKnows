"""
ORM 妯″瀷灞??鏁版嵁搴撹〃鍒?Python 瀵硅薄鐨勬槧灏?
鎵€鏈夌殑琛ㄧ粨鏋勫畾涔夐兘鍦?models/ 鐩綍涓嬶細
  - Source:  淇℃伅婧愶紙GitHub銆丠uggingFace銆丷eddit 绛夛級
  - Article: 閲囬泦鍒扮殑囩珷堟牳蹇冨疄浣擄級
  - QualityScore: AI 璐ㄩ噺璇勫垎鐨勫洓涓淮搴︽槑缁?  - User: ㄦ埛圴1 绠€鍖栵紝棰勭暀澶氱鎴凤級
  - Bookmark: ㄦ埛鏀惰棌
  - DailyReport: AI 熸垚鐨勬棩鎶?  - BugFix: Bug 淇璁板綍堝彂鐜般€佸垎鏋愩€佷慨澶嶅叏娴佺▼瀛樻。?
浣跨敤 SQLAlchemy 2.0 澹版槑寮忔槧灏勯鏍?(Mapped + mapped_column)銆?"""

from .source import Source
from .article import Article, QualityScore
from .user import User, Bookmark
from .daily_report import DailyReport
from .bug_fix import BugFix
from .system_config import SystemConfig

__all__ = [
    "Source", "Article", "QualityScore", "User", "Bookmark",
    "DailyReport", "BugFix", "SystemConfig",
]
