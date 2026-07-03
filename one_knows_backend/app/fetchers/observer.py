"""
Observer 閲囬泦鍣??鎶撳彇 The Observer 鐨?AI 鐗堝潡囩珷

鏁版嵁婧? https://observer.co.uk/tags/artificial-intelligence/

The Observer 鏄嫳鍥借€佺墝濯掍綋岀幇?Tortoise Media 杩愯惀屼笓娉ㄦ繁搴?AI 鍒嗘瀽?  - AI 浼︾悊銆佹斂绛栥€佸晢涓氥€佹枃鍖栫瓑鎵瑰垽鎬ц瑙?  - 鐭ュ悕涓撴爮浣滃: John Naughton, Patricia Clarke, Matthew Bishop
  - 姣忓ぉ 1-3 绡?AI 鐩稿叧囩珷岃川閲忛珮銆佷笉鐖嗛噺

鎶€鏈鐐?
  - 浣跨敤 HTML 瑙ｆ瀽堟棤 RSS feed?  - 鏍囩椤垫寜 offset 鍒嗛〉: /tags/artificial-intelligence/ ?/40 ?/60 ?...
  - 姣忛〉 20 鏉℃枃绔犲崱鐗囷紝鍚爣棰樸€佷綔鑰呫€佹棩鏈熴€佹憳瑕?"""

import logging
import re
from datetime import datetime, timezone
from typing import Optional

import httpx
from bs4 import BeautifulSoup

from .base import BaseFetcher, RawArticle, register_fetcher

logger = logging.getLogger(__name__)

BASE_URL = "https://observer.co.uk"
TAG_URL = f"{BASE_URL}/tags/artificial-intelligence"


class ObserverFetcher(BaseFetcher):
    """The Observer AI 鐗堝潡閲囬泦鍣?""

    async def fetch(self) -> list[RawArticle]:
        """
        鎶撳彇 Observer AI 鏍囩椤电殑囩珷鍒楄〃銆?
        config.pages: 鎶撳彇椤垫暟堟瘡椤?~20 鏉★級岄粯璁?2堢害 40 绡囷級
        """
        pages = self.config.get("pages", 2)
        return await self._fetch_tag_pages(pages)

    async def _fetch_tag_pages(self, pages: int) -> list[RawArticle]:
        """鍒嗛〉鎶撳彇鏍囩椤?""
        all_articles: list[RawArticle] = []
        seen_urls: set[str] = set()

        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/125.0.0.0 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        }

        async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
            for page in range(pages):
                # 绗竴椤垫棤 offset 鍚庣紑
                url = TAG_URL if page == 0 else f"{TAG_URL}/{page * 20}"
                try:
                    resp = await client.get(url, headers=headers)
                    if resp.status_code != 200:
                        logger.warning(
                            f"[{self.source.slug}] HTTP {resp.status_code} on page {page}: {url}"
                        )
                        break

                    articles = self._parse_tag_page(resp.text, seen_urls)
                    if not articles:
                        logger.info(
                            f"[{self.source.slug}] No new articles on page {page}, stopping"
                        )
                        break

                    all_articles.extend(articles)
                    logger.info(
                        f"[{self.source.slug}] Page {page + 1}: {len(articles)} articles"
                    )

                except httpx.TimeoutException:
                    logger.warning(f"[{self.source.slug}] Timeout on page {page}")
                    break
                except Exception as e:
                    logger.error(f"[{self.source.slug}] Error on page {page}: {e}")
                    break

        logger.info(
            f"[{self.source.slug}] Total: {len(all_articles)} articles from {pages} pages"
        )
        return all_articles

    def _parse_tag_page(self, html: str, seen_urls: set[str]) -> list[RawArticle]:
        """瑙ｆ瀽鏍囩椤?HTML屾彁鍙栨枃绔犲垪琛?""
        soup = BeautifulSoup(html, "lxml")
        articles: list[RawArticle] = []

        # Observer 鐨勬枃绔犲崱鐗囬€氬父鏄?<article> 鎴栧甫 class 鐨?<div>
        # 灏濊瘯澶氱閫夋嫨鍣ㄩ€傞厤涓嶅悓鐨勯〉闈㈢粨鏋?        cards = (
            soup.find_all("article")
            or soup.select("[class*='card']")
            or soup.select("[class*='article']")
            or soup.select("[class*='story']")
            or soup.select("[class*='post']")
        )

        if not cards:
            # 鍥為€€氭壘鎵€鏈夊寘鍚摼鎺ョ殑鍖哄潡
            cards = soup.select("a[href*='/202']")

        for card in cards:
            try:
                article = self._card_to_article(card, soup)
                if article and article.url not in seen_urls:
                    seen_urls.add(article.url)
                    articles.append(article)
            except Exception:
                continue

        # 濡傛灉 card 瑰紡娌℃壘鍒帮紝鍥為€€鍒板叏囨悳绱㈤摼鎺?        if not articles:
            articles = self._fallback_link_extraction(soup, seen_urls)

        return articles

    def _card_to_article(
        self, card, soup: BeautifulSoup
    ) -> Optional[RawArticle]:
        """浠庢枃绔犲崱鐗囦腑鎻愬彇淇℃伅"""
        # 鏍囬鍜岄摼鎺?        link_tag = card.find("a") if card.name != "a" else card
        if card.name != "a":
            # 鎵炬爣棰橀摼鎺ワ紙閫氬父鏄?<h2>/<h3> 鍐呯殑 <a>?            heading = card.find(["h1", "h2", "h3", "h4"])
            if heading:
                link_tag = heading.find("a") or heading

        if not link_tag or link_tag.name != "a":
            return None

        title = (link_tag.get_text(strip=True) or "").strip()
        href = link_tag.get("href", "")
        if not title or not href:
            return None

        # 琛ュ叏鐩稿 URL
        url = href if href.startswith("http") else f"{BASE_URL}{href}"

        # 杩囨护氬彧瑕?/202 骞翠唤鐨勯摼鎺ワ紙2024/2025/2026夛紝鎺掗櫎瀵艰埅/鏍囩閾炬帴
        if not re.search(r"/202\d/", url):
            return None

        # 浣滆€?        author = None
        author_el = card.select_one("[class*='author'], [class*='byline'], [rel='author']")
        if author_el:
            author = author_el.get_text(strip=True)
        if not author:
            # 灏濊瘯浠庨摼鎺ヤ腑鎻愬彇浣滆€咃紙Observer URL 鏍煎紡: /author/name?            # 鎴栦粠 byline 囨湰涓彁鍙?            byline_text = card.get_text()
            byline_match = re.search(r"By\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)", byline_text)
            if byline_match and "Observer" not in byline_match.group(1):
                author = byline_match.group(1)

        # 鏃ユ湡
        published_at = None
        time_el = card.find("time")
        if time_el:
            dt = time_el.get("datetime", "")
            if dt:
                try:
                    published_at = datetime.fromisoformat(dt.replace("Z", "+00:00"))
                except (ValueError, TypeError):
                    pass

        # 鎽樿
        summary = None
        summary_el = card.select_one("[class*='excerpt'], [class*='summary'], [class*='dek'], [class*='standfirst'], p")
        if summary_el:
            summary = summary_el.get_text(strip=True)[:2000]

        return RawArticle(
            title=title[:500],
            url=url,
            author=author,
            summary=summary,
            published_at=published_at,
        )

    def _fallback_link_extraction(
        self, soup: BeautifulSoup, seen_urls: set[str]
    ) -> list[RawArticle]:
        """鍥為€€规氫粠椤甸潰涓彁鍙栨墍鏈?/202x/ 囩珷閾炬帴"""
        articles: list[RawArticle] = []
        links = soup.select(f"a[href*='/202']")

        for a in links:
            href = a.get("href", "")
            url = href if href.startswith("http") else f"{BASE_URL}{href}"
            title = a.get_text(strip=True)

            if not title or len(title) < 15 or url in seen_urls:
                continue
            # 杩囨护闈炴枃绔犻摼鎺?            if any(skip in href.lower() for skip in ["/tags/", "/author/", "/search/", "/category/"]):
                continue
            if not re.search(r"/202\d/", url):
                continue

            seen_urls.add(url)

            # 灏濊瘯鎵剧埗鍏冪礌涓殑浣滆€呭拰鎽樿
            parent = a.parent
            for _ in range(4):  # 寰€涓婃壘 4 灞?                if parent is None:
                    break
                text = parent.get_text(strip=True)
                author_match = re.search(r"By\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)", text)
                author = author_match.group(1) if author_match and "Observer" not in author_match.group(1) else None
                parent = parent.parent

            articles.append(
                RawArticle(
                    title=title[:500],
                    url=url,
                    author=None,  # 鍥為€€规涓嶆彁鍙栦綔鑰?                    published_at=None,
                )
            )

        return articles


# 娉ㄥ唽鍒板叏灞€閲囬泦鍣ㄦ敞鍐岃〃
register_fetcher("observer", ObserverFetcher)
