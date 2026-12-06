from src.interfaces.handler import IUpdateHandler
from src.interfaces.client import IMessageSender
from src.interfaces.parser import IInputParser
from src.interfaces.service import IUserLookupService
from src.interfaces.formatter import IMessageFormatter
from src.models.update import Update
from src.models.query import QueryType


class LookupMessageHandler(IUpdateHandler):
    """
    Handles user lookup queries (numerical ID and Username).
    Adheres to IUpdateHandler interface (OCP & SRP).
    """

    def __init__(
        self,
        sender: IMessageSender,
        parser: IInputParser,
        lookup_service: IUserLookupService,
        formatter: IMessageFormatter,
    ) -> None:
        self._sender = sender
        self._parser = parser
        self._lookup_service = lookup_service
        self._formatter = formatter

    def can_handle(self, update: Update) -> bool:
        """Handles any incoming text message that is not an handled slash command."""
        if not update.message or not update.message.text:
            return False

        parsed = self._parser.parse(update.message.text)
        # We handle IDs, Usernames, and general text queries (invalid or unrecognized)
        return parsed.query_type in (
            QueryType.ID,
            QueryType.USERNAME,
            QueryType.INVALID,
        )

    async def handle(self, update: Update) -> None:
        """Processes the lookup or reports an invalid input error."""
        if not update.message or not update.message.text:
            return

        chat_id = update.message.chat.id
        msg_id = update.message.message_id
        parsed = self._parser.parse(update.message.text)

        if parsed.query_type == QueryType.INVALID:
            reply_text = self._formatter.format_invalid_input()
        else:
            result = await self._lookup_service.lookup(parsed)
            reply_text = self._formatter.format_lookup_result(result)

        await self._sender.send_message(
            chat_id=chat_id,
            text=reply_text,
            reply_to_message_id=msg_id,
        )
