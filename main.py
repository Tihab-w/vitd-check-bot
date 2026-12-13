"""Entry point: `python main.py`."""
from __future__ import annotations

import logging
import os
import sys
from functools import partial

from telegram import BotCommand, Update
from telegram.ext import Application

from bot.handlers import AppContext, register_handlers
from core.ai import analyze
from core.config import ConfigError, Settings
from core.health import start_health_server
from core.scoring import load_weights
from db.repo import Repository

log = logging.getLogger("vitd")

COMMANDS = [
    BotCommand("start", "Start a screening"),
    BotCommand("restart", "Start over"),
    BotCommand("cancel", "Cancel"),
    BotCommand("history", "Past results"),
    BotCommand("language", "Change language"),
    BotCommand("privacy", "What I store"),
    BotCommand("deletemydata", "Erase my data"),
    BotCommand("help", "Help"),
]


async def _post_init(application: Application) -> None:
    """Register the command menu. A slow network must not stop the bot starting."""
    try:
        await application.bot.set_my_commands(COMMANDS)
    except Exception as exc:  # noqa: BLE001
        log.warning("Could not register the command menu (%s). The bot will still run.", type(exc).__name__)


def main() -> int:
    try:
        settings = Settings.from_env()
    except ConfigError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 2

    logging.basicConfig(
        level=getattr(logging, settings.log_level, logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    # httpx logs full request URLs at INFO, and Telegram URLs contain the bot token.
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)

    # Hosts such as Render set PORT and expect a web service: open a tiny health endpoint.
    port = os.getenv("PORT", "").strip()
    if port.isdigit():
        start_health_server(int(port))
        log.info("Health endpoint listening on port %s", port)

    load_weights()  # fail fast on a bad scoring config
    repo = Repository(settings.db_url, settings.session_ttl_hours)
    repo.init_db()

    analyzer = partial(analyze, settings) if settings.anthropic_api_key else None
    if analyzer is None:
        log.warning("ANTHROPIC_API_KEY not set: running with rule-based scoring only (no AI layer).")

    # Generous timeouts so a slow connection does not cause failures.
    builder = (
        Application.builder()
        .token(settings.telegram_token)
        .post_init(_post_init)
        .connect_timeout(30)
        .read_timeout(30)
        .write_timeout(30)
        .pool_timeout(30)
        .get_updates_connect_timeout(30)
        .get_updates_read_timeout(30)
        .get_updates_write_timeout(30)
        .get_updates_pool_timeout(30)
    )
    # Optional: set PROXY_URL in .env (e.g. http://127.0.0.1:8080 or socks5://127.0.0.1:1080)
    # if Telegram is only reachable through a proxy/VPN.
    proxy = os.getenv("PROXY_URL", "").strip()
    if proxy:
        builder = builder.proxy(proxy).get_updates_proxy(proxy)
        log.info("Using proxy for Telegram connections.")
    application = builder.build()
    application.bot_data["ctx"] = AppContext(settings=settings, repo=repo, analyzer=analyzer)
    register_handlers(application)

    log.info("VitD Check bot started (model=%s, admins=%d)", settings.model_name, len(settings.admin_ids))
    # bootstrap_retries=-1: keep retrying at start-up instead of crashing when the network is down.
    application.run_polling(allowed_updates=Update.ALL_TYPES, bootstrap_retries=-1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
