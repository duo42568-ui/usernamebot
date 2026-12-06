from typing import Protocol, runtime_checkable
from src.models.update import Update


@runtime_checkable
class IUpdateHandler(Protocol):
    """Protocol for handling incoming bot updates."""
    def can_handle(self, update: Update) -> bool:
        """Determines if this handler should process the given update."""
        ...

    async def handle(self, update: Update) -> None:
        """Processes the update."""
        ...
