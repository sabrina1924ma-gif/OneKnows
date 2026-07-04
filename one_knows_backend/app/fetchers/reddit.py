from .base import BaseFetcher, RawArticle, register_fetcher


@register_fetcher("reddit")
class RedditFetcher(BaseFetcher):
    async def fetch(self) -> list[RawArticle]:
        return []
