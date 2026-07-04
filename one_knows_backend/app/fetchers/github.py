from .base import BaseFetcher, RawArticle, register_fetcher


@register_fetcher("github")
class GitHubFetcher(BaseFetcher):
    async def fetch(self) -> list[RawArticle]:
        return []
