from src.models.chat import ChatInfo
from src.models.query import ParsedQuery, QueryType, LookupResult
from src.services.message_formatter import PersianMessageFormatter


def test_format_start_and_help_messages():
    formatter = PersianMessageFormatter()
    start_msg = formatter.format_start_message()
    help_msg = formatter.format_help_message()
    invalid_msg = formatter.format_invalid_input()

    assert "خوش آمدید" in start_msg
    assert "راهنما" in help_msg
    assert "نامعتبر" in invalid_msg


def test_format_lookup_result_for_id_with_username():
    formatter = PersianMessageFormatter()
    chat = ChatInfo(
        id=12345678,
        type="private",
        username="testuser",
        first_name="تست",
        last_name="کاربر",
    )
    query = ParsedQuery(query_type=QueryType.ID, raw_input="12345678", target_value="12345678")
    result = LookupResult(success=True, query=query, chat=chat)

    formatted = formatter.format_lookup_result(result)
    assert "12345678" in formatted
    assert "@testuser" in formatted
    assert "تست کاربر" in formatted
    assert "کاربر (شخصی)" in formatted


def test_format_lookup_result_for_id_without_username():
    formatter = PersianMessageFormatter()
    chat = ChatInfo(
        id=88888888,
        type="private",
        username=None,
        first_name="کاربر بی نام کاربری",
    )
    query = ParsedQuery(query_type=QueryType.ID, raw_input="88888888", target_value="88888888")
    result = LookupResult(success=True, query=query, chat=chat)

    formatted = formatter.format_lookup_result(result)
    assert "88888888" in formatted
    assert "نام کاربری (Username) ندارد" in formatted


def test_format_lookup_result_for_username():
    formatter = PersianMessageFormatter()
    chat = ChatInfo(
        id=55555555,
        type="channel",
        username="mychannel",
        title="کانال آموزشی",
    )
    query = ParsedQuery(query_type=QueryType.USERNAME, raw_input="@mychannel", target_value="@mychannel")
    result = LookupResult(success=True, query=query, chat=chat)

    formatted = formatter.format_lookup_result(result)
    assert "55555555" in formatted
    assert "@mychannel" in formatted
    assert "کانال آموزشی" in formatted
    assert "کانال" in formatted


def test_format_lookup_failure():
    formatter = PersianMessageFormatter()
    query = ParsedQuery(query_type=QueryType.ID, raw_input="9999", target_value="9999")
    result = LookupResult(
        success=False,
        query=query,
        error_message="کاربری با این مشخصات یافت نشد.",
    )

    formatted = formatter.format_lookup_result(result)
    assert "❌" in formatted
    assert "یافت نشد" in formatted
