from typing import Optional
from src.interfaces.client import IChatFetcher
from src.interfaces.service import IUserLookupService
from src.models.query import ParsedQuery, QueryType, LookupResult


class UserLookupService(IUserLookupService):
    """
    Domain service responsible for executing user and chat lookups.
    Only depends on the IChatFetcher abstraction (ISP & DIP).
    """

    def __init__(self, chat_fetcher: IChatFetcher) -> None:
        self._chat_fetcher = chat_fetcher

    async def lookup(self, query: ParsedQuery) -> LookupResult:
        """Perform lookup according to the query type."""
        if query.query_type not in (QueryType.ID, QueryType.USERNAME):
            return LookupResult(
                success=False,
                query=query,
                error_message="نوع ورودی برای جستجو نامعتبر است.",
            )

        target = query.target_value
        # If target is numeric, convert to int for the API
        lookup_target: int | str = int(target) if query.query_type == QueryType.ID else target

        chat_info = await self._chat_fetcher.get_chat(lookup_target)

        if chat_info is None:
            return LookupResult(
                success=False,
                query=query,
                error_message="کاربر یا کانالی با این شناسه یا نام کاربری یافت نشد.",
            )

        return LookupResult(
            success=True,
            query=query,
            chat=chat_info,
        )
