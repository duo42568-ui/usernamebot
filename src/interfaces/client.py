from typing import Protocol, Optional, runtime_checkable
from src.models.chat import ChatInfo
from src.models.update import Update


@runtime_checkable
class IChatFetcher(Protocol):
    """Protocol for fetching chat and user information."""
    async def get_chat(self, chat_id: int | str) -> Optional[ChatInfo]:
        """Retrieve chat details by numerical ID or @username."""
        ...


@runtime_checkable
class IMessageSender(Protocol):
    """Protocol for sending messages back to users/chats."""
    async def send_message(
        self,
        chat_id: int,
        text: str,
        reply_to_message_id: Optional[int] = None,
    ) -> bool:
        """Send a text message to a chat."""
        ...


@runtime_checkable
class IUpdateFetcher(Protocol):
    """Protocol for polling updates from the bot server."""
    async def get_updates(
        self,
        offset: Optional[int] = None,
        limit: int = 50,
        timeout: int = 25,
    ) -> list[Update]:
        """Poll incoming updates."""
        ...
