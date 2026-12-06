import logging
from typing import Optional, Any, Dict, List
import httpx

from src.interfaces.client import IChatFetcher, IMessageSender, IUpdateFetcher
from src.models.chat import ChatInfo
from src.models.update import Update

logger = logging.getLogger(__name__)


class BaleApiClient(IChatFetcher, IMessageSender, IUpdateFetcher):
    """
    Concrete implementation of Bale Bot API client using httpx.
    Adheres to IChatFetcher, IMessageSender, and IUpdateFetcher interfaces.
    """

    def __init__(self, token: str, base_url: str = "https://tapi.bale.ai/bot") -> None:
        self._token = token
        self._base_endpoint = f"{base_url.rstrip('/')}{token}"
        self._client: Optional[httpx.AsyncClient] = None

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(timeout=httpx.Timeout(30.0, connect=10.0))
        return self._client

    async def close(self) -> None:
        """Close the underlying HTTP client session."""
        if self._client is not None and not self._client.is_closed:
            await self._client.aclose()
            self._client = None

    async def get_me(self) -> Optional[Dict[str, Any]]:
        """Verify token and get bot details."""
        client = await self._get_client()
        url = f"{self._base_endpoint}/getMe"
        try:
            response = await client.get(url)
            data = response.json()
            if data.get("ok"):
                return data.get("result")
            logger.error(f"getMe failed: {data}")
            return None
        except Exception as e:
            logger.error(f"Error connecting to Bale API in getMe: {e}")
            return None

    async def get_chat(self, chat_id: int | str) -> Optional[ChatInfo]:
        """
        Fetch chat or user information by ID or @username.
        Returns ChatInfo if found, None if chat does not exist or error occurs.
        """
        client = await self._get_client()
        url = f"{self._base_endpoint}/getChat"
        payload = {"chat_id": chat_id}

        try:
            response = await client.post(url, json=payload)
            data = response.json()

            if not data.get("ok"):
                logger.info(f"getChat for {chat_id} returned not ok: {data.get('description')}")
                return None

            result = data.get("result", {})
            return ChatInfo(
                id=result.get("id"),
                type=result.get("type", "private"),
                username=result.get("username"),
                first_name=result.get("first_name"),
                last_name=result.get("last_name"),
                title=result.get("title"),
                bio=result.get("bio"),
                description=result.get("description"),
            )
        except Exception as e:
            logger.error(f"Exception while executing get_chat for '{chat_id}': {e}")
            return None

    async def send_message(
        self,
        chat_id: int,
        text: str,
        reply_to_message_id: Optional[int] = None,
    ) -> bool:
        """Send a message to a chat."""
        client = await self._get_client()
        url = f"{self._base_endpoint}/sendMessage"
        payload: Dict[str, Any] = {
            "chat_id": chat_id,
            "text": text,
        }
        if reply_to_message_id is not None:
            payload["reply_to_message_id"] = reply_to_message_id

        try:
            response = await client.post(url, json=payload)
            data = response.json()
            if data.get("ok"):
                return True
            logger.warning(f"sendMessage failed: {data}")
            return False
        except Exception as e:
            logger.error(f"Exception while sending message to {chat_id}: {e}")
            return False

    async def get_updates(
        self,
        offset: Optional[int] = None,
        limit: int = 50,
        timeout: int = 25,
    ) -> List[Update]:
        """Poll incoming updates."""
        client = await self._get_client()
        url = f"{self._base_endpoint}/getUpdates"
        payload: Dict[str, Any] = {
            "limit": limit,
            "timeout": timeout,
        }
        if offset is not None:
            payload["offset"] = offset

        try:
            # We add a slight margin to client timeout to allow server-side long polling
            response = await client.post(url, json=payload, timeout=timeout + 10.0)
            data = response.json()
            if not data.get("ok"):
                logger.warning(f"getUpdates returned non-ok: {data}")
                return []

            updates = [Update.from_dict(item) for item in data.get("result", [])]
            return updates
        except httpx.ReadTimeout:
            # Normal for long polling when no updates arrive
            return []
        except Exception as e:
            logger.error(f"Exception during get_updates: {e}")
            return []
