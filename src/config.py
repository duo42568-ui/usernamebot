import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv


@dataclass(frozen=True)
class BotConfig:
    """Immutable application configuration dataclass."""
    token: str
    base_url: str = "https://tapi.bale.ai/bot"
    poll_timeout: int = 25
    poll_limit: int = 50

    @classmethod
    def from_env(cls, env_path: str | Path | None = None) -> "BotConfig":
        """Load and validate configuration from environment variables."""
        if env_path:
            load_dotenv(dotenv_path=env_path)
        else:
            load_dotenv()

        token = os.getenv("BALE_BOT_TOKEN", "").strip()
        if not token:
            raise ValueError(
                "خطا: مقدار BALE_BOT_TOKEN در متغیرهای محیطی یا فایل .env تنظیم نشده است!\n"
                "لطفاً توکن ربات بله خود را در فایل .env وارد کنید."
            )

        base_url = os.getenv("BALE_API_BASE_URL", "https://tapi.bale.ai/bot").strip()
        poll_timeout = int(os.getenv("POLL_TIMEOUT", "25"))

        return cls(
            token=token,
            base_url=base_url,
            poll_timeout=poll_timeout,
        )
