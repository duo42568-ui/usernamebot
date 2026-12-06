from src.interfaces.handler import IUpdateHandler
from src.interfaces.client import IMessageSender
from src.interfaces.parser import IInputParser
from src.interfaces.formatter import IMessageFormatter
from src.models.update import Update
from src.models.query import QueryType


class StartCommandHandler(IUpdateHandler):
    """
    Handles /start and /help bot commands.
    Adheres to IUpdateHandler interface (OCP & SRP).
    """

    def __init__(
        self,
        sender: IMessageSender,
        parser: IInputParser,
        formatter: IMessageFormatter,
    ) -> None:
        self._sender = sender
        self._parser = parser
        self._formatter = formatter

    def can_handle(self, update: Update) -> bool:
        """Determines if the update contains /start or /help."""
        if not update.message or not update.message.text:
            return False

        parsed = self._parser.parse(update.message.text)
        return (
            parsed.query_type == QueryType.COMMAND
            and parsed.command_name in ("start", "help")
        )

    async def handle(self, update: Update) -> None:
        """Sends the appropriate greeting or help response."""
        if not update.message or not update.message.text:
            return

        chat_id = update.message.chat.id
        parsed = self._parser.parse(update.message.text)

        if parsed.command_name == "start":
            text = self._formatter.format_start_message()
        else:
            text = self._formatter.format_help_message()

        await self._sender.send_message(
            chat_id=chat_id,
            text=text,
            reply_to_message_id=update.message.message_id,
        )
