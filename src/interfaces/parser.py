from typing import Protocol, Optional, runtime_checkable
from src.models.query import ParsedQuery


@runtime_checkable
class IInputParser(Protocol):
    """Protocol for parsing and classifying raw user input."""
    def parse(self, text: Optional[str]) -> ParsedQuery:
        """Parse raw text input into a structured query object."""
        ...
