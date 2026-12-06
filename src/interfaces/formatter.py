from typing import Protocol, runtime_checkable
from src.models.query import LookupResult


@runtime_checkable
class IMessageFormatter(Protocol):
    """Protocol for formatting bot output messages for users."""
    def format_lookup_result(self, result: LookupResult) -> str:
        """Format the outcome of a lookup (both success and failure)."""
        ...

    def format_start_message(self) -> str:
        """Format the welcome/start message."""
        ...

    def format_help_message(self) -> str:
        """Format the help message."""
        ...

    def format_invalid_input(self) -> str:
        """Format a message notifying the user of invalid input."""
        ...
