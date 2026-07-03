"""
閲囬泦鍣ㄦā鍧??瀵煎叆鎵€鏈夊叿浣撻噰闆嗗櫒岃Е鍙?register_fetcher() 鑷姩娉ㄥ唽

姣忎釜閲囬泦鍣ㄦā鍧楀湪瀵煎叆鏃堕€氳繃 register_fetcher(slug, class) 娉ㄥ唽鑷繁鍒板叏灞€娉ㄥ唽琛ㄣ€?fetcher_service.py 涓殑 run_all_fetchers() 閫氳繃 slug 鏌ユ壘宸叉敞鍐岀殑閲囬泦鍣ㄥ苟鎵ц銆?
v2 淇℃伅婧?
  - github: GitHub Trending
  - reddit: Reddit AI 绀惧尯坮/MachineLearning 绛夛級
  - observer: The Observer AI 鐗堝潡堟繁搴﹀垎鏋?璇勮?"""

from . import github
from . import reddit
from . import observer
