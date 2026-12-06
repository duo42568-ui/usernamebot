import asyncio
import logging
import signal
import sys
from pathlib import Path

# Ensure project root is in sys.path
root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

from src.config import BotConfig
from src.client.bale_client import BaleApiClient
from src.services.input_parser import InputParser
from src.services.user_lookup import UserLookupService
from src.services.message_formatter import PersianMessageFormatter
from src.handlers.start_handler import StartCommandHandler
from src.handlers.lookup_handler import LookupMessageHandler
from src.bot.dispatcher import BotDispatcher
from src.bot.poller import BalePollingEngine

# Setup structured logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("IDFinderBot")


async def main() -> None:
    """
    Composition root: configures and wires all dependencies according
    to the Dependency Inversion Principle (DIP).
    """
    # 1. Load configuration
    try:
        config = BotConfig.from_env()
    except ValueError as e:
        logger.error(str(e))
        sys.exit(1)

    # 2. Infrastructure: API Client
    client = BaleApiClient(token=config.token, base_url=config.base_url)

    # Check connection and token validity
    logger.info("در حال اعتبارسنجی توکن ربات بله...")
    bot_info = await client.get_me()
    if not bot_info:
        logger.error(
            "اعتبارسنجی توکن با شکست مواجه شد! لطفاً از صحت BALE_BOT_TOKEN در فایل .env مطمئن شوید."
        )
        await client.close()
        sys.exit(1)

    bot_username = bot_info.get("username", "Unknown")
    bot_name = bot_info.get("first_name", "Bot")
    logger.info(f"اتصال برقرار شد! نام ربات: {bot_name} (@{bot_username})")

    # 3. Domain & Application Services
    parser = InputParser()
    lookup_service = UserLookupService(chat_fetcher=client)
    formatter = PersianMessageFormatter()

    # 4. Handlers (OCP & SRP)
    start_handler = StartCommandHandler(
        sender=client,
        parser=parser,
        formatter=formatter,
    )
    lookup_handler = LookupMessageHandler(
        sender=client,
        parser=parser,
        lookup_service=lookup_service,
        formatter=formatter,
    )

    # 5. Dispatcher & Polling Engine
    dispatcher = BotDispatcher()
    dispatcher.register_handler(start_handler)
    dispatcher.register_handler(lookup_handler)

    poller = BalePollingEngine(
        update_fetcher=client,
        dispatcher=dispatcher,
        poll_timeout=config.poll_timeout,
        poll_limit=config.poll_limit,
    )

    # Graceful shutdown handler
    def shutdown_signal():
        logger.info("دریافت سیگنال توقف... در حال بستن سرویس‌ها.")
        poller.stop()

    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, shutdown_signal)
        except NotImplementedError:
            # Windows may not support add_signal_handler for all signals
            pass

    try:
        await poller.start()
    finally:
        await client.close()
        logger.info("ربات با موفقیت خاموش شد.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("ربات متوقف گردید.")
