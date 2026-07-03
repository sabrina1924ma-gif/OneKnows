"""
GitHub Trending 閲囬泦鍣?v3 ?澶氭椂闂寸獥 + 宸紓鍖栭槇鍊兼悳绱?
璁捐婕旇繘坴1 ?v2 ?v3夛細
  v1 闂?    - topic:ai+topic:machine-learning+... 鏄?AND 閫昏緫屽嚑涔庢棤浠撳簱鍛戒腑
    - 鍙彇 description 瀛楁堜竴鍙ヨ瘽夛紝涓枃鎽樿鏃犳硶鍙嶆槧椤圭洰瀹為檯鍐呭
    - 鏃?GITHUB_TOKEN 鏀寔?0 req/hr 闄愬埗涓ラ噸

  v2 规?    - 姣忎釜 topic 鐙珛鎼滅储 ?鍚堝苟鍘婚噸圤R 璇箟?    - 棰濆鎼滅储"杩?N 澶╁垱寤?鐨勬柊椤圭洰堝叧閿瘝 + 浣庨棬妲?50 鏄燂級
    - 鑾峰彇 README ?LLM 鐞嗚В椤圭洰瀹為檯鍐呭
    - 鏀寔 GITHUB_TOKEN?000 req/hr?
  v3 鏀硅繘堟湰娆★級?    - 鏇挎崲鍗曚竴浣庨棬妲?trending 鎼滅储涓轰笁涓樊寮傚寲鎼滅储?      鈶?杩?7 澶╁垱寤?+ 鈮?00 鏄??鐖嗗彂鍨嬫柊椤圭洰
      鈶?杩?30 澶╁垱寤?+ 鈮?000 鏄??楂樻垚闀挎柊椤圭洰
      鈶?杩?7 澶╂椿璺?pushed) + 鈮?00 鏄??鑰侀」鐩繎鏈熺獊鐒舵椿璺?    - 鍘绘帀鍏抽敭璇嶅尮閰嶏紙涓嶅彲闈狅級岀洿鎺ョ敤鏃堕棿绐?+ 鏄熺骇闃堝€?    - 鍙嫭绔嬪紑鍏虫瘡涓悳绱㈢淮搴?
API 璋冪敤閲忎及绠楋紙鏈?Token夛細
  - topic 鎼滅储 脳 10 = 10 娆?  - 宸紓鍖栨悳绱?脳 3 = 3 娆?  - README 脳 15 = 15 娆?  - 鎬昏 ~28 娆?/ 鍛ㄦ湡?000 req/hr 缁扮话鏈変綑
"""

import base64
import logging
import os
from datetime import datetime, timedelta, timezone

import httpx

from .base import BaseFetcher, RawArticle, register_fetcher

logger = logging.getLogger(__name__)

GITHUB_API = "https://api.github.com"

# 榛樿鎼滅储鐨?AI 鐩稿叧 topic ?瑕嗙洊涓昏鎶€鏈柟鍚?DEFAULT_TOPICS = [
    "ai", "machine-learning", "deep-learning",
    "llm", "nlp", "generative-ai",
    "rag", "agent", "transformer",
    "langchain", "open-source",
]


# 鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲
# v3 宸紓鍖栨悳绱㈤厤缃殑榛樿鍊?# 鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲

# 杩戜竴鍛ㄦ柊椤圭洰歴tar 鈮?500
WEEKLY_NEW_DAYS = 7
WEEKLY_NEW_STARS = 300
WEEKLY_NEW_PER_PAGE = 30

# 杩戜竴鏈堟柊椤圭洰歴tar 鈮?1000
MONTHLY_NEW_DAYS = 30
MONTHLY_NEW_STARS = 500
MONTHLY_NEW_PER_PAGE = 30

# 杩戜竴鍛ㄦ椿璺冮」鐩紙pushed_at夛細star 鈮?500
# 鎹曟崏閭ｄ簺鍒涘缓杈冩棭浣嗚繎鏈熺獊鐒舵椿璺?鐖嗙伀鐨勯」鐩?WEEKLY_ACTIVE_DAYS = 7
WEEKLY_ACTIVE_STARS = 500
WEEKLY_ACTIVE_PER_PAGE = 40


class GitHubFetcher(BaseFetcher):
    """GitHub Trending 浠撳簱閲囬泦鍣?v3"""

    async def fetch(self) -> list[RawArticle]:
        """
        澶氱淮搴︽悳绱?+ README 鑾峰彇?          1. 鎸?topic 閫愪釜鎼滅储 ?鍚堝苟鍘婚噸
          2a. 杩?7 澶╁垱寤?+ 鈮?00 鏄燂紙鐖嗗彂鍨嬫柊椤圭洰?          2b. 杩?30 澶╁垱寤?+ 鈮?000 鏄燂紙楂樻垚闀挎柊椤圭洰?          2c. 杩?7 澶╂椿璺?+ 鈮?00 鏄燂紙鑰侀」鐩繎鏈熺獊鐒舵椿璺冿級
          3. 瀵规帓鍚嶉潬鍓嶇殑浠撳簱鑾峰彇 README 鍐呭
        """
        topics = self.config.get("topics", DEFAULT_TOPICS)
        min_stars = self.config.get("min_stars", 50)
        max_per_topic = self.config.get("max_per_topic", 12)
        fetch_readme = self.config.get("fetch_readme", True)
        readme_limit = self.config.get("readme_limit", 15)

        # 鈹€鈹€ v3 板氬樊寮傚寲鎼滅储寮€鍏?鈹€鈹€
        search_weekly_new = self.config.get("search_weekly_new", True)
        search_monthly_new = self.config.get("search_monthly_new", True)
        search_weekly_active = self.config.get("search_weekly_active", True)

        # 鈹€鈹€ v2 鍏煎氭棫鐨?search_trending 瀛楁 鈹€鈹€
        # 濡傛灉 source.yaml 涓繕鍐欎簡 search_trending/trending_days 鑰佸瓧娈碉紝
        # 涓旀柊瀛楁鏈樉寮忛厤缃紝鍒欑敤鏃у瓧娈电殑鍊间綔涓哄厹搴?        if "search_weekly_new" not in self.config and "search_trending" in self.config:
            search_weekly_new = self.config.get("search_trending", True)

        # 璇诲彇 token 浼樺厛绾э細OS 鐜鍙橀噺 > .env (via settings) > sources.yaml config
        from ..config import settings
        github_token = (
            os.getenv("GITHUB_TOKEN")
            or settings.GITHUB_TOKEN
            or self.config.get("github_token", "")
        )

        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "OneKnows/1.0",
        }
        if github_token:
            headers["Authorization"] = f"Bearer {github_token}"
            logger.info(f"[{self.source.slug}] Using GITHUB_TOKEN (5000 req/hr)")
        else:
            logger.warning(
                f"[{self.source.slug}] No GITHUB_TOKEN set ?60 req/hr limit. "
                f"Set env GITHUB_TOKEN for better results."
            )

        async with httpx.AsyncClient(timeout=30.0) as client:
            # 鈹€鈹€ 绗?1 姝ワ細鎸?topic 閫愪釜鎼滅储 鈹€鈹€
            all_repos: dict[int, dict] = {}  # repo_id ?repo dict岃嚜鍔ㄥ幓閲?
            for topic in topics:
                if len(all_repos) >= 80:
                    break

                repos = await self._search_topic(
                    client, headers, topic, max_per_topic, min_stars
                )
                for repo in repos:
                    rid = repo.get("id")
                    if rid and rid not in all_repos:
                        all_repos[rid] = repo

                logger.debug(
                    f"[{self.source.slug}] topic:{topic} ?{len(repos)} repos, "
                    f"cumulative unique: {len(all_repos)}"
                )

            # 鈹€鈹€ 绗?2a 姝ワ細杩戜竴鍛ㄦ柊椤圭洰堚墺500 鏄燂級 鈹€鈹€
            if search_weekly_new:
                weekly_new = await self._search_by_date(
                    client,
                    headers,
                    days=self.config.get("weekly_new_days", WEEKLY_NEW_DAYS),
                    star_threshold=self.config.get(
                        "weekly_new_stars", WEEKLY_NEW_STARS
                    ),
                    per_page=self.config.get(
                        "weekly_new_per_page", WEEKLY_NEW_PER_PAGE
                    ),
                    date_field="created",
                )
                for repo in weekly_new:
                    rid = repo.get("id")
                    if rid and rid not in all_repos:
                        all_repos[rid] = repo
                logger.info(
                    f"[{self.source.slug}] Weekly new (鈮?d, 鈮?00鈽? ?"
                    f"{len(weekly_new)} repos"
                )

            # 鈹€鈹€ 绗?2b 姝ワ細杩戜竴鏈堟柊椤圭洰堚墺1000 鏄燂級 鈹€鈹€
            if search_monthly_new:
                monthly_new = await self._search_by_date(
                    client,
                    headers,
                    days=self.config.get("monthly_new_days", MONTHLY_NEW_DAYS),
                    star_threshold=self.config.get(
                        "monthly_new_stars", MONTHLY_NEW_STARS
                    ),
                    per_page=self.config.get(
                        "monthly_new_per_page", MONTHLY_NEW_PER_PAGE
                    ),
                    date_field="created",
                )
                for repo in monthly_new:
                    rid = repo.get("id")
                    if rid and rid not in all_repos:
                        all_repos[rid] = repo
                logger.info(
                    f"[{self.source.slug}] Monthly new (鈮?0d, 鈮?000鈽? ?"
                    f"{len(monthly_new)} repos"
                )

            # 鈹€鈹€ 绗?2c 姝ワ細杩戜竴鍛ㄦ椿璺冮」鐩紙鈮?00 鏄燂級 鈹€鈹€
            if search_weekly_active:
                weekly_active = await self._search_by_date(
                    client,
                    headers,
                    days=self.config.get("weekly_active_days", WEEKLY_ACTIVE_DAYS),
                    star_threshold=self.config.get(
                        "weekly_active_stars", WEEKLY_ACTIVE_STARS
                    ),
                    per_page=self.config.get(
                        "weekly_active_per_page", WEEKLY_ACTIVE_PER_PAGE
                    ),
                    date_field="pushed",
                )
                for repo in weekly_active:
                    rid = repo.get("id")
                    if rid and rid not in all_repos:
                        all_repos[rid] = repo
                logger.info(
                    f"[{self.source.slug}] Weekly active (鈮?d pushed, 鈮?00鈽? ?"
                    f"{len(weekly_active)} repos"
                )

            # 鈹€鈹€ 鎺掑簭 & 鎴柇 鈹€鈹€
            repos = sorted(
                all_repos.values(),
                key=lambda r: r.get("stargazers_count", 0),
                reverse=True,
            )
            logger.info(
                f"[{self.source.slug}] Total unique repos: {len(repos)} "
                f"(from {len(topics)} topics + v3 multi-window search)"
            )

            # 鈹€鈹€ 绗?3 姝ワ細鑾峰彇 README堢悊瑙ｉ」鐩疄闄呭唴瀹癸級 鈹€鈹€
            articles: list[RawArticle] = []
            readme_count = 0

            for i, repo in enumerate(repos[:50]):
                readme_text = None
                if fetch_readme and readme_count < readme_limit:
                    readme_text = await self._fetch_readme(
                        client, headers, repo.get("full_name", "")
                    )
                    if readme_text:
                        readme_count += 1

                article = self._repo_to_article(repo, readme_text)
                articles.append(article)

            logger.info(
                f"[{self.source.slug}] Fetched README for {readme_count}/{len(articles)} repos"
            )

        return articles

    # 鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺?    # 鎼滅储规硶
    # 鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺?
    async def _search_topic(
        self,
        client: httpx.AsyncClient,
        headers: dict,
        topic: str,
        per_page: int,
        min_stars: int,
    ) -> list[dict]:
        """鎼滅储鐗瑰畾 topic 鐨勯珮鏄熶粨搴?""
        url = (
            f"{GITHUB_API}/search/repositories"
            f"?q=topic:{topic}+stars:>={min_stars}"
            f"&sort=stars"
            f"&order=desc"
            f"&per_page={per_page}"
        )
        return await self._do_search(client, headers, url)

    async def _search_by_date(
        self,
        client: httpx.AsyncClient,
        headers: dict,
        days: int,
        star_threshold: int,
        per_page: int,
        date_field: str = "created",
    ) -> list[dict]:
        """
        鎸夋椂闂寸獥 + 鏄熺骇闃堝€兼悳绱粨搴撱€?
        Args:
            days: 鏃堕棿绐楀彛堝ぉ夛紝鎼滅储杩?N 澶╁唴鐨勪粨搴?            star_threshold: 鏈€浣?star 鏁?            per_page: 鍗曟鎼滅储杩斿洖鏁伴噺
            date_field: 鏃ユ湡瀛楁 ?"created"堝垱寤烘棩鏈燂級鎴?"pushed"堟渶鍚庢帹閫佹棩鏈燂級
        """
        since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%d")

        url = (
            f"{GITHUB_API}/search/repositories"
            f"?q={date_field}:>={since}+stars:>={star_threshold}"
            f"&sort=stars"
            f"&order=desc"
            f"&per_page={per_page}"
        )
        return await self._do_search(client, headers, url)

    async def _do_search(
        self, client: httpx.AsyncClient, headers: dict, url: str
    ) -> list[dict]:
        """鎵ц涓€娆℃悳绱㈣姹傦紝澶勭悊 rate limit 鍜岄敊璇?""
        try:
            resp = await client.get(url, headers=headers)

            if resp.status_code == 403:
                remaining = resp.headers.get("x-ratelimit-remaining", "?")
                reset_ts = resp.headers.get("x-ratelimit-reset", "?")
                logger.warning(
                    f"[{self.source.slug}] GitHub API rate limit exceeded "
                    f"(remaining={remaining}, reset={reset_ts}) ?"
                    f"stopping further searches this cycle"
                )
                return []

            if resp.status_code == 422:
                logger.warning(
                    f"[{self.source.slug}] GitHub API 422: {resp.text[:200]}"
                )
                return []

            if resp.status_code != 200:
                logger.error(
                    f"[{self.source.slug}] GitHub API {resp.status_code}: "
                    f"{resp.text[:200]}"
                )
                return []

            data = resp.json()
            return data.get("items", [])

        except httpx.TimeoutException:
            logger.warning(f"[{self.source.slug}] Timeout: {url[:80]}")
            return []
        except Exception as e:
            logger.error(f"[{self.source.slug}] Search error: {e}")
            return []

    # 鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺?    # README 鑾峰彇
    # 鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺?
    async def _fetch_readme(
        self,
        client: httpx.AsyncClient,
        headers: dict,
        full_name: str,
    ) -> str | None:
        """
        鑾峰彇浠撳簱 README 鍐呭銆?
        浣跨敤 GitHub Contents API岃繑鍥?base64 缂栫爜鐨勫唴瀹广€?        鍙彇鍓?2500 瀛楃岃冻浠ヨ LLM 鐞嗚В椤圭洰鏄仛浠€涔堢殑銆?        """
        try:
            resp = await client.get(
                f"{GITHUB_API}/repos/{full_name}/readme",
                headers=headers,
            )

            if resp.status_code != 200:
                return None

            data = resp.json()
            content_b64 = data.get("content", "")
            if not content_b64:
                return None

            raw = base64.b64decode(content_b64).decode("utf-8", errors="replace")

            return raw[:2500]

        except Exception:
            return None

    # 鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺?    # 鏁版嵁杞崲
    # 鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺?
    def _repo_to_article(
        self, repo: dict, readme: str | None = None
    ) -> RawArticle:
        """灏?GitHub API 杩斿洖鐨?repo 瀵硅薄 + README 杞崲涓?RawArticle"""
        full_name = repo.get("full_name", "")
        description = repo.get("description") or ""
        html_url = repo.get("html_url", "")
        owner = repo.get("owner", {})
        stars = repo.get("stargazers_count", 0)
        language = repo.get("language") or ""
        topics_list = repo.get("topics", [])
        homepage = repo.get("homepage") or ""

        title = f"[{stars}猸怾 {full_name}"
        if language:
            title += f" ({language})"

        summary_parts = []
        if description:
            summary_parts.append(description)
        if topics_list:
            summary_parts.append(f"Topics: {', '.join(topics_list[:10])}")
        if homepage:
            summary_parts.append(f"Homepage: {homepage}")

        if readme:
            readme_excerpt = readme[:1500]
            summary_parts.append(f"README: {readme_excerpt}")

        summary = " | ".join(summary_parts) if summary_parts else None

        published_at = None
        pushed_str = repo.get("pushed_at")
        if pushed_str:
            try:
                published_at = datetime.fromisoformat(pushed_str.replace("Z", "+00:00"))
            except (ValueError, TypeError):
                pass

        if not published_at:
            created_str = repo.get("created_at")
            if created_str:
                try:
                    published_at = datetime.fromisoformat(
                        created_str.replace("Z", "+00:00")
                    )
                except (ValueError, TypeError):
                    pass

        return RawArticle(
            title=title[:500],
            url=html_url,
            author=owner.get("login"),
            summary=summary[:4000] if summary else None,
            published_at=published_at,
            extra={
                "stars": stars,
                "language": language,
                "topics": topics_list,
            },
        )


# 娉ㄥ唽鍒板叏灞€閲囬泦鍣ㄦ敞鍐岃〃
register_fetcher("github", GitHubFetcher)
