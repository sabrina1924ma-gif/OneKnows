"""
Reddit 閲囬泦鍣??鎶撳彇 AI 鐩稿叧瀛愮増鍧楃儹闂ㄥ笘瀛?
浣跨敤 Reddit 鍏紑 JSON API堟棤闇€ OAuth屾棤闇€璁よ瘉?
  GET /r/{subreddit}/{sort}.json?limit=25

鎶€鏈鐐?
  - 姣忎釜 subreddit 鐙珛璇锋眰岄敊璇殧绂?  - append .json 鍒颁换浣?Reddit URL 鍗冲彲鑾峰緱 JSON 鏁版嵁
  - selftext堟枃鏈笘夊拰 url堥摼鎺ュ笘夐兘浣滀负鎽樿鐨勪竴閮ㄥ垎
  - Reddit 瀵规棤璁よ瘉璇锋眰鏈夐鐜囬檺鍒讹紝浣跨敤 User-Agent 鏍囪瘑
"""

import logging
from datetime import datetime, timezone

import httpx

from .base import BaseFetcher, RawArticle, register_fetcher

logger = logging.getLogger(__name__)

REDDIT_BASE = "https://www.reddit.com"


class RedditFetcher(BaseFetcher):
    """Reddit 瀛愮増鍧楃儹闂ㄥ笘瀛愰噰闆嗗櫒"""

    async def fetch(self) -> list[RawArticle]:
        """
        鎶撳彇閰嶇疆鐨勫瓙鐗堝潡鐑棬甯栧瓙銆?
        config.subreddits: 瀛愮増鍧楀垪琛紝濡?["MachineLearning", "LocalLLaMA"]
        config.sort: 鎺掑簭瑰紡 (hot / new / top)岄粯璁?"hot"
        config.limit: 姣忎釜瀛愮増鍧楁姄鍙栨暟閲忥紝榛樿 25
        """
        subreddits = self.config.get("subreddits", ["MachineLearning"])
        sort = self.config.get("sort", "hot")
        limit = self.config.get("limit", 25)

        articles: list[RawArticle] = []

        # 閫愪釜璇锋眰瀛愮増鍧楋紙Reddit 瀵瑰苟琛岃姹傛晱鎰燂紝椤哄簭璇锋眰鏇村畨鍏級
        for sub in subreddits:
            try:
                sub_articles = await self._fetch_subreddit(sub, sort, limit)
                articles.extend(sub_articles)
                logger.info(
                    f"[{self.source.slug}] r/{sub}/{sort} ?{len(sub_articles)} posts"
                )
            except Exception as e:
                logger.error(
                    f"[{self.source.slug}] Failed to fetch r/{sub}: {e}"
                )
                continue

        return articles

    # ---- 鍐呴儴杈呭姪 ----

    async def _fetch_subreddit(
        self, subreddit: str, sort: str, limit: int
    ) -> list[RawArticle]:
        """鎶撳彇鍗曚釜瀛愮増鍧楃殑甯栧瓙"""
        url = f"{REDDIT_BASE}/r/{subreddit}/{sort}.json?limit={limit}"

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(
                url,
                headers={
                    "User-Agent": "OneKnows/1.0 (news aggregator bot; contact@example.com)",
                },
            )

            if resp.status_code == 429:
                logger.warning(
                    f"[{self.source.slug}] Reddit rate limited on r/{subreddit}"
                )
                return []

            if resp.status_code != 200:
                logger.warning(
                    f"[{self.source.slug}] Reddit r/{subreddit} returned {resp.status_code}"
                )
                return []

            data = resp.json()
            children = data.get("data", {}).get("children", [])

            articles = []
            for child in children:
                post = child.get("data", {})
                article = self._post_to_article(post, subreddit)
                if article:
                    articles.append(article)

            return articles

    def _post_to_article(self, post: dict, subreddit: str) -> RawArticle | None:
        """灏?Reddit 甯栧瓙鏁版嵁杞崲涓?RawArticle"""
        title = post.get("title", "").strip()
        if not title:
            return None

        # 杩囨护缃《甯栵紙stickied posts?        if post.get("stickied"):
            return None

        score = post.get("score", 0)
        num_comments = post.get("num_comments", 0)
        author = post.get("author", "[deleted]")
        permalink = post.get("permalink", "")
        post_url = f"{REDDIT_BASE}{permalink}"

        # 鎽樿鍐呭
        selftext = post.get("selftext", "")
        external_url = post.get("url", "")
        is_self = post.get("is_self", False)

        summary_parts = []
        if selftext:
            # 鎴彇鍓?500 瀛楃浣滀负鎽樿
            summary_parts.append(selftext[:500])
        if external_url and not is_self:
            summary_parts.append(f"Link: {external_url}")

        flair = post.get("link_flair_text", "")
        if flair:
            title = f"[{flair}] {title}"

        # 鏍囬杩藉姞浜掑姩鏁版嵁
        title = f"[挰{num_comments} 猬唟score}] {title}"

        # 鍙戝竷鏃堕棿
        published_at = None
        created_utc = post.get("created_utc")
        if created_utc:
            published_at = datetime.fromtimestamp(created_utc, tz=timezone.utc)

        return RawArticle(
            title=title[:500],
            url=post_url,
            author=author,
            summary=" | ".join(summary_parts)[:2000] if summary_parts else None,
            published_at=published_at,
            extra={
                "subreddit": subreddit,
                "score": score,
                "num_comments": num_comments,
                "is_self": is_self,
                "flair": flair,
            },
        )


# 娉ㄥ唽鍒板叏灞€閲囬泦鍣ㄦ敞鍐岃〃
register_fetcher("reddit", RedditFetcher)
