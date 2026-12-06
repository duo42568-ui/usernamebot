import pytest
from typing import Optional, Dict
from src.interfaces.client import IChatFetcher
from src.models.chat import ChatInfo
from src.models.query import ParsedQuery, QueryType
from src.services.user_lookup import UserLookupService


class MockChatFetcher(IChatFetcher):
    """Mock implementation of IChatFetcher for testing (LSP & DIP)."""

    def __init__(self, storage: Dict[str | int, ChatInfo]) -> None:
        self.storage = storage
        self.called_with = []

    async def get_chat(self, chat_id: int | str) -> Optional[ChatInfo]:
        self.called_with.append(chat_id)
        return self.storage.get(chat_id)


@pytest.fixture
def mock_storage():
    user_chat = ChatInfo(
        id=12345678,
        type="private",
        username="alireza",
        first_name="علیرضا",
        last_name="رضایی",
    )
    user_without_username = ChatInfo(
        id=87654321,
        type="private",
        username=None,
        first_name="محمد",
    )
    channel_chat = ChatInfo(
        id=-10011223344,
        type="channel",
        username="tech_channel",
        title="کانال فناوری",
    )

    return {
        12345678: user_chat,
        "@alireza": user_chat,
        87654321: user_without_username,
        -10011223344: channel_chat,
        "@tech_channel": channel_chat,
    }


@pytest.mark.asyncio
async def test_lookup_by_id_success(mock_storage):
    fetcher = MockChatFetcher(mock_storage)
    service = UserLookupService(chat_fetcher=fetcher)

    query = ParsedQuery(query_type=QueryType.ID, raw_input="12345678", target_value="12345678")
    result = await service.lookup(query)

    assert result.success is True
    assert result.chat is not None
    assert result.chat.id == 12345678
    assert result.chat.username == "alireza"
    assert fetcher.called_with == [12345678]


@pytest.mark.asyncio
async def test_lookup_by_username_success(mock_storage):
    fetcher = MockChatFetcher(mock_storage)
    service = UserLookupService(chat_fetcher=fetcher)

    query = ParsedQuery(query_type=QueryType.USERNAME, raw_input="@alireza", target_value="@alireza")
    result = await service.lookup(query)

    assert result.success is True
    assert result.chat is not None
    assert result.chat.id == 12345678
    assert result.chat.full_name == "علیرضا رضایی"
    assert fetcher.called_with == ["@alireza"]


@pytest.mark.asyncio
async def test_lookup_not_found(mock_storage):
    fetcher = MockChatFetcher(mock_storage)
    service = UserLookupService(chat_fetcher=fetcher)

    query = ParsedQuery(query_type=QueryType.ID, raw_input="99999999", target_value="99999999")
    result = await service.lookup(query)

    assert result.success is False
    assert result.chat is None
    assert "یافت نشد" in (result.error_message or "")


@pytest.mark.asyncio
async def test_lookup_invalid_query_type(mock_storage):
    fetcher = MockChatFetcher(mock_storage)
    service = UserLookupService(chat_fetcher=fetcher)

    query = ParsedQuery(query_type=QueryType.INVALID, raw_input="invalid")
    result = await service.lookup(query)

    assert result.success is False
    assert len(fetcher.called_with) == 0
