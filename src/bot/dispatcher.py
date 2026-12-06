import logging
from typing import List
from src.interfaces.handler import IUpdateHandler
from src.models.update import Update

logger = logging.getLogger(__name__)


class BotDispatcher:
    """
    Dispatches updates to registered handlers (OCP).
    New handlers can be registered without modifying this class.
    """

    def __init__(self, handlers: List[IUpdateHandler] | None = None) -> None:
        self._handlers: List[IUpdateHandler] = handlers if handlers is not None else []

    def register_handler(self, handler: IUpdateHandler) -> "BotDispatcher":
        """Register a new handler."""
        self._handlers.append(handler)
        return self

    async def dispatch(self, update: Update) -> bool:
        """Find the first matching handler and invoke it."""
        for handler in self._handlers:
            try:
                if handler.can_handle(update):
                    await handler.handle(update)
                    return True
            except Exception as e:
                logger.error(f"Error executing handler {handler.__class__.__name__}: {e}", exc_info=True)
                return False

        logger.debug(f"No handler found for update id: {update.update_id}")
        return False
