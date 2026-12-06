from dataclasses import dataclass
from enum import Enum, auto
from typing import Optional
from src.models.chat import ChatInfo


class QueryType(Enum):
    """Categorization of user input."""
    ID = auto()          # Numerical ID (e.g., 12345678 or -1001234567)
    USERNAME = auto()    # Username (e.g., @myuser or myuser)
    COMMAND = auto()     # Bot command (e.g., /start, /help)
    EMPTY = auto()       # Empty or whitespace only
    INVALID = auto()     # Invalid characters/format


@dataclass(frozen=True)
class ParsedQuery:
    """Outcome of parsing user input."""
    query_type: QueryType
    raw_input: str
    target_value: str = ""       # e.g., '123456789' or '@username'
    command_name: str = ""       # e.g., 'start'


@dataclass(frozen=True)
class LookupResult:
    """Outcome of looking up a user/chat."""
    success: bool
    query: ParsedQuery
    chat: Optional[ChatInfo] = None
    error_message: Optional[str] = None
