from dataclasses import dataclass
from typing import Optional, Any, Dict


@dataclass(frozen=True)
class User:
    """Represents a Bale user who sent a message."""
    id: int
    is_bot: bool = False
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    username: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "User":
        return cls(
            id=data.get("id", 0),
            is_bot=data.get("is_bot", False),
            first_name=data.get("first_name"),
            last_name=data.get("last_name"),
            username=data.get("username"),
        )


@dataclass(frozen=True)
class Chat:
    """Represents the chat in which a message was sent."""
    id: int
    type: str

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Chat":
        return cls(
            id=data.get("id", 0),
            type=data.get("type", "private"),
        )


@dataclass(frozen=True)
class Message:
    """Represents a message received from Bale."""
    message_id: int
    chat: Chat
    from_user: Optional[User] = None
    text: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Message":
        chat = Chat.from_dict(data.get("chat", {}))
        from_user = User.from_dict(data["from"]) if "from" in data and data["from"] else None
        return cls(
            message_id=data.get("message_id", 0),
            chat=chat,
            from_user=from_user,
            text=data.get("text"),
        )


@dataclass(frozen=True)
class Update:
    """Represents an incoming update from getUpdates."""
    update_id: int
    message: Optional[Message] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Update":
        message = Message.from_dict(data["message"]) if "message" in data and data["message"] else None
        return cls(
            update_id=data.get("update_id", 0),
            message=message,
        )
