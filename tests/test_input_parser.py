import pytest
from src.services.input_parser import InputParser
from src.models.query import QueryType


@pytest.fixture
def parser():
    return InputParser()


def test_empty_and_whitespace_input(parser):
    assert parser.parse(None).query_type == QueryType.EMPTY
    assert parser.parse("").query_type == QueryType.EMPTY
    assert parser.parse("   \n\t  ").query_type == QueryType.EMPTY


def test_command_parsing(parser):
    res_start = parser.parse("/start")
    assert res_start.query_type == QueryType.COMMAND
    assert res_start.command_name == "start"

    res_help = parser.parse("/help")
    assert res_help.query_type == QueryType.COMMAND
    assert res_help.command_name == "help"

    res_args = parser.parse("/start 12345")
    assert res_args.query_type == QueryType.COMMAND
    assert res_args.command_name == "start"


def test_numerical_id_parsing(parser):
    res = parser.parse("123456789")
    assert res.query_type == QueryType.ID
    assert res.target_value == "123456789"

    # Negative ID (common for channels and supergroups)
    res_neg = parser.parse("-100987654321")
    assert res_neg.query_type == QueryType.ID
    assert res_neg.target_value == "-100987654321"


def test_persian_and_arabic_digits(parser):
    # Persian digits: ۱۲۳۴۵۶۷۸۹
    res_fa = parser.parse("۱۲۳۴۵۶۷۸۹")
    assert res_fa.query_type == QueryType.ID
    assert res_fa.target_value == "123456789"

    # Arabic digits: ١٢٣٤٥٦٧٨٩
    res_ar = parser.parse("١٢٣٤٥٦٧٨٩")
    assert res_ar.query_type == QueryType.ID
    assert res_ar.target_value == "123456789"


def test_username_parsing(parser):
    # With @
    res_at = parser.parse("@bale_developer")
    assert res_at.query_type == QueryType.USERNAME
    assert res_at.target_value == "@bale_developer"

    # Without @
    res_no_at = parser.parse("bale_developer")
    assert res_no_at.query_type == QueryType.USERNAME
    assert res_no_at.target_value == "@bale_developer"

    # Minimal length username (3 chars)
    res_short = parser.parse("dev")
    assert res_short.query_type == QueryType.USERNAME
    assert res_short.target_value == "@dev"


def test_invalid_input(parser):
    res_text = parser.parse("سلام چطوری خوبی؟")
    assert res_text.query_type == QueryType.INVALID

    res_special = parser.parse("user@name#123")
    assert res_special.query_type == QueryType.INVALID
