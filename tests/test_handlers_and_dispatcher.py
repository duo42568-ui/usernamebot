import pytest
from typing import Optional, List, Dict, Any
from src.interfaces.client import IMessageSender
from src.models.update import Update, Message, Chat, User
from src.models.chat import ChatInfo
from src.models.query import ParsedQuery, QueryType, LookupResult
from src.services.input_parser import InputParser
from src.services.message_formatter import PersianMessageFormatter
from src.handlers.start_handler import StartCommandHandler
from src.handlers.lookup_handler import LookupMessageHandler
from src.bot.dispatcher import BotDispatcher


class MockMessageSender(IMessageSender):
    """Mock implementation of IMessageSender (LSP & DIP)."""

    def __init__(self) -> None:
        self.sent_messages: List[Dict[str, Any]] = []

    async def send_message(
        self,
        chat_id: int,
        text: str,
        reply_to_message_id: Optional[int] = None,
    ) -> bool:
        self.sent_messages.append({
            "chat_id": chat_id,
            "text": text,
            "reply_to_message_id": reply_to_message_id,
        })
        return True


class MockLookupService:
    """Mock implementation of IUserLookupService."""

    async def lookup(self, query: ParsedQuery) -> LookupResult:
        if query.target_value in ("111", "@testuser"):
            return LookupResult(
                success=True,
                query=query,
                chat=ChatInfo(id=111, type="private", username="testuser", first_name="Ali"),
            )
        return LookupResult(
            success=False,
            query=query,
            error_message="یافت نشد",
        )


def make_update(text: str, chat_id: int = 12345, msg_id: int = 1) -> Update:
    return Update(
        update_id=100,
        message=Message(
            message_id=msg_id,
            chat=Chat(id=chat_id, type="private"),
            from_user=User(id=chat_id, first_name="User"),
            text=text,
        ),
    )


@pytest.mark.asyncio
async def test_start_command_handler():
    sender = MockMessageSender()
    parser = InputParser()
    formatter = PersianMessageFormatter()

    handler = StartCommandHandler(sender=sender, parser=parser, formatter=formatter)

    update_start = make_update("/start")
    assert handler.can_handle(update_start) is True
    await handler.handle(update_start)

    assert len(sender.sent_messages) == 1
    assert sender.sent_messages[0]["chat_id"] == 12345
    assert "خوش آمدید" in sender.sent_messages[0]["text"]


@pytest.mark.asyncio
async def test_lookup_message_handler_found():
    sender = MockMessageSender()
    parser = InputParser()
    formatter = PersianMessageFormatter()
    lookup_service = MockLookupService()

    handler = LookupMessageHandler(
        sender=sender,
        parser=parser,
        lookup_service=lookup_service,
        formatter=formatter,
    )

    update = make_update("111")
    assert handler.can_handle(update) is True
    await handler.handle(update)

    assert len(sender.sent_messages) == 1
    assert "@testuser" in sender.sent_messages[0]["text"]
    assert "111" in sender.sent_messages[0]["text"]


@pytest.mark.asyncio
async def test_lookup_message_handler_invalid_input():
    sender = MockMessageSender()
    parser = InputParser()
    formatter = PersianMessageFormatter()
    lookup_service = MockLookupService()

    handler = LookupMessageHandler(
        sender=sender,
        parser=parser,
        lookup_service=lookup_service,
        formatter=formatter,
    )

    update = make_update("سلام عزیزم چطوری")
    assert handler.can_handle(update) is True
    await handler.handle(update)

    assert len(sender.sent_messages) == 1
    assert "نامعتبر" in sender.sent_messages[0]["text"]


@pytest.mark.asyncio
async def test_dispatcher_routes_correctly():
    sender = MockMessageSender()
    parser = InputParser()
    formatter = PersianMessageFormatter()
    lookup_service = MockLookupService()

    start_handler = StartCommandHandler(sender=sender, parser=parser, formatter=formatter)
    lookup_handler = LookupMessageHandler(
        sender=sender,
        parser=parser,
        lookup_service=lookup_service,
        formatter=formatter,
    )

    dispatcher = BotDispatcher([start_handler, lookup_handler])

    # 1. Dispatch /start
    res_start = await dispatcher.dispatch(make_update("/start"))
    assert res_start is True
    assert "خوش آمدید" in sender.sent_messages[0]["text"]

    # 2. Dispatch Username query
    res_lookup = await dispatcher.dispatch(make_update("@testuser"))
    assert res_lookup is True
    assert "111" in sender.sent_messages[1]["text"]
