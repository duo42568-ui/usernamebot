import asyncio
import logging
from typing import Optional
from src.interfaces.client import IUpdateFetcher
from src.bot.dispatcher import BotDispatcher

logger = logging.getLogger(__name__)


class BalePollingEngine:
    """
    Manages the long-polling loop for receiving and dispatching updates from Bale.
    Depends on IUpdateFetcher abstraction and BotDispatcher (DIP & SRP).
    """

    def __init__(
        self,
        update_fetcher: IUpdateFetcher,
        dispatcher: BotDispatcher,
        poll_timeout: int = 25,
        poll_limit: int = 50,
    ) -> None:
        self._update_fetcher = update_fetcher
        self._dispatcher = dispatcher
        self._poll_timeout = poll_timeout
        self._poll_limit = poll_limit
        self._is_running = False
        self._last_offset: Optional[int] = None

    async def start(self) -> None:
        """Start long-polling loop."""
        self._is_running = True
        logger.info("ربات بله با موفقیت شروع به کار کرد. در حال دریافت پیام‌ها...")

        while self._is_running:
            try:
                updates = await self._update_fetcher.get_updates(
                    offset=self._last_offset,
                    limit=self._poll_limit,
                    timeout=self._poll_timeout,
                )

                for update in updates:
                    # Update offset to avoid receiving duplicate updates
                    self._last_offset = update.update_id + 1
                    # Dispatch to handler concurrently or sequentially
                    asyncio.create_task(self._dispatcher.dispatch(update))

            except asyncio.CancelledError:
                logger.info("حلقه دریافت متوقف شد.")
                break
            except Exception as e:
                logger.error(f"خطا در دریافت پیام‌ها (Polling): {e}")
                await asyncio.sleep(3.0)

    def stop(self) -> None:
        """Signals the polling loop to stop."""
        self._is_running = False
