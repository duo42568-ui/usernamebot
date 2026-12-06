import re
from typing import Optional
from src.interfaces.parser import IInputParser
from src.models.query import QueryType, ParsedQuery


class InputParser(IInputParser):
    """
    Parses and normalizes raw user input into structured queries.
    Handles Persian/Arabic numerals, command recognition, and username normalization.
    """

    # Persian & Arabic digits translation table
    _PERSIAN_ARABIC_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")

    # Regular expressions for validation
    _ID_PATTERN = re.compile(r"^-?\d+$")
    _USERNAME_PATTERN = re.compile(r"^@?([a-zA-Z0-9_]{3,32})$")
    _COMMAND_PATTERN = re.compile(r"^/([a-zA-Z0-9_]+)")

    def parse(self, text: Optional[str]) -> ParsedQuery:
        """Parse raw text and return a ParsedQuery object."""
        if text is None:
            return ParsedQuery(query_type=QueryType.EMPTY, raw_input="")

        cleaned = text.strip()
        if not cleaned:
            return ParsedQuery(query_type=QueryType.EMPTY, raw_input="")

        # Check for commands first (/start, /help, etc.)
        cmd_match = self._COMMAND_PATTERN.match(cleaned)
        if cmd_match:
            command_name = cmd_match.group(1).lower()
            return ParsedQuery(
                query_type=QueryType.COMMAND,
                raw_input=cleaned,
                command_name=command_name,
            )

        # Convert Persian / Arabic numerals to English digits
        normalized = cleaned.translate(self._PERSIAN_ARABIC_DIGITS)

        # Check if the normalized string is a numerical ID
        if self._ID_PATTERN.match(normalized):
            return ParsedQuery(
                query_type=QueryType.ID,
                raw_input=cleaned,
                target_value=normalized,
            )

        # Check if input is a valid username
        user_match = self._USERNAME_PATTERN.match(normalized)
        if user_match:
            username_body = user_match.group(1)
            return ParsedQuery(
                query_type=QueryType.USERNAME,
                raw_input=cleaned,
                target_value=f"@{username_body}",
            )

        # If it doesn't match known patterns
        return ParsedQuery(
            query_type=QueryType.INVALID,
            raw_input=cleaned,
        )
