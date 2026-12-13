"""Settings loaded from environment variables / .env file."""
from __future__ import annotations

import hashlib
import hmac
import os
from dataclasses import dataclass

from dotenv import load_dotenv


class ConfigError(RuntimeError):
    """Raised when required configuration is missing or invalid."""


def _int_env(name: str, default: int) -> int:
    raw = os.getenv(name, "").strip()
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError as exc:
        raise ConfigError(f"{name} must be an integer, got {raw!r}") from exc


@dataclass(frozen=True)
class Settings:
    """Application settings."""

    telegram_token: str
    anthropic_api_key: str
    model_name: str
    db_url: str
    hash_salt: str
    admin_ids: frozenset[int]
    daily_limit: int
    session_ttl_hours: int
    log_level: str

    @classmethod
    def from_env(cls) -> "Settings":
        """Read settings from the environment (and a local .env file if present)."""
        load_dotenv()
        token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
        if not token:
            raise ConfigError("TELEGRAM_BOT_TOKEN is missing. Get one from @BotFather and put it in .env")
        salt = os.getenv("HASH_SALT", "").strip()
        if len(salt) < 16:
            raise ConfigError(
                "HASH_SALT is missing or too short (min 16 chars). Generate one with:\n"
                '  python -c "import secrets; print(secrets.token_hex(32))"'
            )
        admin_raw = os.getenv("ADMIN_IDS", "")
        try:
            admins = frozenset(int(x) for x in admin_raw.replace(";", ",").split(",") if x.strip())
        except ValueError as exc:
            raise ConfigError("ADMIN_IDS must be comma-separated numeric Telegram IDs") from exc
        return cls(
            telegram_token=token,
            anthropic_api_key=os.getenv("ANTHROPIC_API_KEY", "").strip(),
            model_name=os.getenv("MODEL_NAME", "claude-sonnet-5-5").strip() or "claude-sonnet-5-5",
            db_url=normalize_db_url(os.getenv("DB_URL", "") or "sqlite:///data/vitd.db"),
            hash_salt=salt,
            admin_ids=admins,
            daily_limit=_int_env("DAILY_LIMIT", 5),
            session_ttl_hours=_int_env("SESSION_TTL_HOURS", 24),
            log_level=os.getenv("LOG_LEVEL", "INFO").strip().upper() or "INFO",
        )


def normalize_db_url(url: str) -> str:
    """Accept the URL styles hosting providers hand out (postgres://, postgresql://)
    and turn them into the SQLAlchemy form that uses the psycopg2 driver."""
    url = url.strip()
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            return "postgresql+psycopg2://" + url[len(prefix):]
    return url


def hash_user(salt: str, telegram_id: int) -> str:
    """One-way keyed hash of a Telegram user ID (HMAC-SHA256)."""
    return hmac.new(salt.encode("utf-8"), str(telegram_id).encode("utf-8"), hashlib.sha256).hexdigest()
