from .base import BaseFetcher, RawArticle, register_fetcher


@register_fetcher("observer")
class ObserverFetcher(BaseFetcher):
    async def fetch(self) -> list[RawArticle]:
        return []
