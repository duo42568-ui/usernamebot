from typing import Protocol, runtime_checkable
from src.models.query import ParsedQuery, LookupResult


@runtime_checkable
class IUserLookupService(Protocol):
    """Protocol for the core user and chat lookup domain service."""
    async def lookup(self, query: ParsedQuery) -> LookupResult:
        """Perform lookup using the parsed query."""
        ...
