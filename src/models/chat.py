from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class ChatInfo:
    """Represents chat / user details returned from Bale API."""
    id: int
    type: str  # 'private', 'channel', 'group', 'supergroup'
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    title: Optional[str] = None
    bio: Optional[str] = None
    description: Optional[str] = None

    @property
    def full_name(self) -> str:
        """Returns the full name if available, otherwise title or empty string."""
        parts = [p for p in (self.first_name, self.last_name) if p]
        if parts:
            return " ".join(parts)
        return self.title or ""

    @property
    def display_type(self) -> str:
        """Returns Persian human-readable chat type."""
        mapping = {
            "private": "کاربر (شخصی)",
            "channel": "کانال",
            "group": "گروه",
            "supergroup": "ابرگروه",
        }
        return mapping.get(self.type, self.type or "نامشخص")
