"""Telegram handlers. The questionnaire state lives in the database (not in
memory), so users can resume after a restart. Never log message text."""
from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass
from typing import Any, Callable

from telegram import Update
from telegram.constants import ParseMode
from telegram.error import BadRequest, NetworkError
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes, MessageHandler, filters

from bot import keyboards as kb
from bot.flow import next_step, prev_step, selected_for, toggle_option
from core.ai import Analyzer
from core.assessment import format_result_message, run_assessment
from core.config import Settings, hash_user
from core.i18n import LANGS, t
from core.questions import AGE_GROUPS, CHECKBOX_STEPS, SEX_OPTIONS, YES_NO
from core.safety import is_minor, sanitize_free_text
from db.repo import Repository, SessionData

log = logging.getLogger(__name__)

LEVEL_EMOJI = {"LOW": "🟢", "MODERATE": "🟠", "HIGH": "🔴"}
CHECKBOX_PROMPT = {"symptoms": "q_symptoms", "lifestyle": "q_lifestyle", "risk": "q_risk"}
LANG_PICKER_TEXT = "Please choose your language / اختر لغتك / ቋንቋዎን ይምረጡ"


@dataclass
class AppContext:
    """Shared objects, stored in application.bot_data['ctx']."""

    settings: Settings
    repo: Repository
    analyzer: Analyzer | None


# --------------------------------------------------------------------------- helpers
def _app(context: ContextTypes.DEFAULT_TYPE) -> AppContext:
    return context.application.bot_data["ctx"]


async def _db(fn: Callable[..., Any], *args: Any) -> Any:
    """Run a blocking repository call in a worker thread."""
    return await asyncio.to_thread(fn, *args)


def _uh(app: AppContext, update: Update) -> str:
    return hash_user(app.settings.hash_salt, update.effective_user.id)


def _telegram_lang(update: Update) -> str:
    code = (update.effective_user.language_code or "en")[:2].lower()
    return code if code in LANGS else "en"


async def _lang_for(app: AppContext, update: Update, uh: str, sess: SessionData | None = None) -> str:
    if sess is not None:
        return sess.lang
    return (await _db(app.repo.last_lang, uh)) or _telegram_lang(update)


async def _deliver(
    update: Update,
    text: str,
    markup: Any = None,
    *,
    md: bool = False,
    edit: bool = False,
) -> None:
    """Send (or edit) a message; falls back to plain text if Markdown parsing fails."""
    query = update.callback_query
    can_edit = edit and query is not None and query.message is not None

    async def go(parse_mode: str | None) -> None:
        kwargs: dict[str, Any] = {"reply_markup": markup}
        if parse_mode:
            kwargs["parse_mode"] = parse_mode
        if can_edit:
            await query.edit_message_text(text, **kwargs)
        else:
            await update.effective_chat.send_message(text, **kwargs)

    try:
        await go(ParseMode.MARKDOWN if md else None)
    except BadRequest as exc:
        message = str(exc).lower()
        if "not modified" in message:
            return
        if md and "parse" in message:
            await go(None)
            return
        raise


async def _save(app: AppContext, uh: str, state: str, lang: str, data: dict[str, Any]) -> None:
    await _db(app.repo.save_session, uh, state, lang, data)


def _new_data() -> dict[str, Any]:
    return {"answers": {}}


async def _over_limit(app: AppContext, uh: str) -> bool:
    return (await _db(app.repo.count_recent, uh, 24)) >= app.settings.daily_limit


# --------------------------------------------------------------------------- presenting steps
async def _present(update: Update, app: AppContext, sess: SessionData, *, edit: bool) -> None:
    """Show the question for the session's current state."""
    lang, state = sess.lang, sess.state
    answers = sess.data.setdefault("answers", {})

    if state == "lang":
        await _deliver(update, LANG_PICKER_TEXT, kb.lang_keyboard(), edit=edit)
    elif state == "consent":
        await _deliver(update, t(lang, "welcome"), kb.consent_keyboard(lang), md=True, edit=edit)
    elif state == "age":
        await _deliver(
            update, t(lang, "q_age"),
            kb.choice_keyboard(lang, "a", AGE_GROUPS, lambda k: t(lang, f"age_{k}")),
            edit=edit,
        )
    elif state == "sex":
        await _deliver(
            update, t(lang, "q_sex"),
            kb.choice_keyboard(lang, "x", SEX_OPTIONS, lambda k: t(lang, k), columns=3, back_step="sex"),
            edit=edit,
        )
    elif state == "country":
        await _deliver(update, t(lang, "q_country"), kb.nav_keyboard(lang, "country"), edit=edit)
    elif state == "pregnant":
        await _deliver(
            update, t(lang, "q_pregnant"),
            kb.choice_keyboard(lang, "p", YES_NO, lambda k: t(lang, k), columns=2, back_step="pregnant"),
            edit=edit,
        )
    elif state in CHECKBOX_STEPS:
        await _deliver(
            update, t(lang, CHECKBOX_PROMPT[state]),
            kb.checkbox_keyboard(lang, state, CHECKBOX_STEPS[state], selected_for(answers, state)),
            edit=edit,
        )
    elif state == "freetext":
        await _deliver(update, t(lang, "q_freetext"), kb.nav_keyboard(lang, "freetext", skip=True), edit=edit)


async def _goto(update: Update, app: AppContext, uh: str, sess: SessionData, state: str, *, edit: bool) -> None:
    sess.state = state
    await _save(app, uh, sess.state, sess.lang, sess.data)
    await _present(update, app, sess, edit=edit)


async def _advance(update: Update, app: AppContext, uh: str, sess: SessionData, *, edit: bool) -> None:
    """Move to the step after the current one (or finish)."""
    answers = sess.data.setdefault("answers", {})
    nxt = next_step(sess.state, answers)
    if nxt is None:
        return
    await _goto(update, app, uh, sess, nxt, edit=edit)


async def _start_new(update: Update, app: AppContext, uh: str, lang: str) -> None:
    sess = SessionData(uh, "lang", lang, _new_data())
    await _save(app, uh, sess.state, sess.lang, sess.data)
    await _present(update, app, sess, edit=False)


# --------------------------------------------------------------------------- finishing
async def _finalize(update: Update, app: AppContext, uh: str, sess: SessionData, free_text: str) -> None:
    lang = sess.lang
    answers = dict(sess.data.get("answers", {}))
    edit = update.callback_query is not None

    if await _over_limit(app, uh):
        await _db(app.repo.delete_session, uh)
        await _deliver(update, t(lang, "rate_limited", n=app.settings.daily_limit), edit=edit)
        return

    await _deliver(update, t(lang, "analyzing"), edit=edit)
    result = await run_assessment(answers, free_text, lang, app.analyzer)

    if result.red_flag:
        log.info("red flag triggered (user %s…): %s", uh[:8], ",".join(result.red_flags))
        await _db(app.repo.delete_session, uh)
        await _deliver(update, t(lang, "red_flag"), md=True)
        return

    stored = dict(answers)
    stored["extra_factors"] = result.extra_factors
    stored["used_ai"] = result.used_ai
    await _db(app.repo.add_assessment, uh, result.level, result.rule_level, result.score, lang, stored)
    await _db(app.repo.delete_session, uh)
    log.info("assessment saved (user %s…): level=%s rule=%s ai=%s", uh[:8], result.level, result.rule_level, result.used_ai)
    await _deliver(update, format_result_message(result, lang), md=True)


# --------------------------------------------------------------------------- commands
async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    app, uh = _app(context), _uh(_app(context), update)
    sess = await _db(app.repo.get_session, uh)
    if sess and sess.state not in ("lang", "consent"):
        await _deliver(update, t(sess.lang, "resume_prompt"), kb.resume_keyboard(sess.lang))
        return
    await _start_new(update, app, uh, _telegram_lang(update))


async def cmd_restart(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    app, uh = _app(context), _uh(_app(context), update)
    await _db(app.repo.delete_session, uh)
    await _start_new(update, app, uh, _telegram_lang(update))


async def cmd_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    app, uh = _app(context), _uh(_app(context), update)
    sess = await _db(app.repo.get_session, uh)
    lang = await _lang_for(app, update, uh, sess)
    await _db(app.repo.delete_session, uh)
    await _deliver(update, t(lang, "cancelled"))


async def cmd_language(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    app, uh = _app(context), _uh(_app(context), update)
    sess = await _db(app.repo.get_session, uh)
    if sess is None:
        await _start_new(update, app, uh, _telegram_lang(update))
        return
    await _deliver(update, LANG_PICKER_TEXT, kb.lang_keyboard())


async def cmd_history(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    app, uh = _app(context), _uh(_app(context), update)
    lang = await _lang_for(app, update, uh)
    items = await _db(app.repo.history, uh, 10)
    if not items:
        await _deliver(update, t(lang, "history_empty"))
        return
    lines = [f"• {i.created_at:%Y-%m-%d %H:%M} UTC — {LEVEL_EMOJI.get(i.risk_level, '')} {i.risk_level}" for i in items]
    await _deliver(update, f"{t(lang, 'history_title')}\n" + "\n".join(lines), md=True)


async def cmd_privacy(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    app, uh = _app(context), _uh(_app(context), update)
    lang = await _lang_for(app, update, uh)
    await _deliver(update, t(lang, "privacy"), md=True)


async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    app, uh = _app(context), _uh(_app(context), update)
    lang = await _lang_for(app, update, uh)
    await _deliver(update, t(lang, "help"))


async def cmd_deletemydata(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    app, uh = _app(context), _uh(_app(context), update)
    lang = await _lang_for(app, update, uh)
    await _db(app.repo.delete_user, uh)
    await _deliver(update, t(lang, "deleted"))


async def cmd_stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    app, uh = _app(context), _uh(_app(context), update)
    lang = await _lang_for(app, update, uh)
    if update.effective_user.id not in app.settings.admin_ids:
        await _deliver(update, t(lang, "not_admin"))
        return
    s = await _db(app.repo.stats)
    await _deliver(update, t(lang, "stats", **s))


# --------------------------------------------------------------------------- buttons
async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    app, uh = _app(context), _uh(_app(context), update)
    data = query.data or ""
    kind, _, rest = data.partition(":")
    sess = await _db(app.repo.get_session, uh)

    if kind == "l":  # language
        if rest not in LANGS:
            return
        if sess is None:
            sess = SessionData(uh, "lang", rest, _new_data())
        sess.lang = rest
        if sess.state == "lang":
            await _goto(update, app, uh, sess, "consent", edit=True)
        else:
            await _save(app, uh, sess.state, sess.lang, sess.data)
            await _deliver(update, t(rest, "lang_set"), edit=True)
            await _present(update, app, sess, edit=False)
        return

    if sess is None:
        lang = await _lang_for(app, update, uh)
        await _deliver(update, t(lang, "no_session"))
        return

    lang = sess.lang
    answers = sess.data.setdefault("answers", {})

    if kind == "r":  # resume / restart
        if rest == "restart":
            await _db(app.repo.delete_session, uh)
            await _start_new(update, app, uh, lang)
        else:
            await _present(update, app, sess, edit=True)
        return

    if kind == "ok":
        if sess.state != "consent":
            return
        if await _over_limit(app, uh):
            await _db(app.repo.delete_session, uh)
            await _deliver(update, t(lang, "rate_limited", n=app.settings.daily_limit), edit=True)
            return
        await _goto(update, app, uh, sess, "age", edit=True)
        return

    if kind == "a" and sess.state == "age" and rest in AGE_GROUPS:
        answers["age_group"] = rest
        if is_minor(rest):
            await _deliver(update, t(lang, "minor_notice"), edit=True)
            await _advance(update, app, uh, sess, edit=False)
        else:
            await _advance(update, app, uh, sess, edit=True)
        return

    if kind == "x" and sess.state == "sex" and rest in SEX_OPTIONS:
        answers["sex"] = rest
        answers.pop("pregnant", None)
        await _advance(update, app, uh, sess, edit=True)
        return

    if kind == "p" and sess.state == "pregnant" and rest in YES_NO:
        answers["pregnant"] = rest
        await _advance(update, app, uh, sess, edit=True)
        return

    if kind == "t":  # toggle checkbox
        step, _, key = rest.partition(":")
        if sess.state != step or step not in CHECKBOX_STEPS:
            return
        selected = toggle_option(answers, step, key)
        await _save(app, uh, sess.state, lang, sess.data)
        try:
            await query.edit_message_reply_markup(kb.checkbox_keyboard(lang, step, CHECKBOX_STEPS[step], selected))
        except BadRequest as exc:
            if "not modified" not in str(exc).lower():
                raise
        return

    if kind == "n" and sess.state == rest and rest in CHECKBOX_STEPS:
        await _advance(update, app, uh, sess, edit=True)
        return

    if kind == "b" and sess.state == rest:
        prev = prev_step(rest, answers)
        if prev is not None:
            await _goto(update, app, uh, sess, prev, edit=True)
        return

    if kind == "s" and sess.state == "freetext" and rest == "freetext":
        await _finalize(update, app, uh, sess, "")
        return


# --------------------------------------------------------------------------- text input
async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    app, uh = _app(context), _uh(_app(context), update)
    text = update.effective_message.text or ""
    sess = await _db(app.repo.get_session, uh)

    if sess is None:
        lang = await _lang_for(app, update, uh)
        await _deliver(update, t(lang, "unknown"))
        return

    lang = sess.lang
    answers = sess.data.setdefault("answers", {})

    if sess.state == "country":
        location = sanitize_free_text(text, 100)
        if not location:
            await _deliver(update, t(lang, "need_text"))
            return
        answers["location"] = location
        await _advance(update, app, uh, sess, edit=False)
    elif sess.state == "freetext":
        await _finalize(update, app, uh, sess, text)
    else:
        await _deliver(update, t(lang, "need_text"))


# --------------------------------------------------------------------------- errors & wiring
async def on_error(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Log the error type + traceback only (never user text) and tell the user."""
    if isinstance(context.error, NetworkError):  # includes TimedOut; the library retries by itself
        log.warning("Network problem talking to Telegram (%s). Retrying automatically.", type(context.error).__name__)
        return
    log.error("Unhandled error: %s", type(context.error).__name__, exc_info=context.error)
    if isinstance(update, Update) and update.effective_chat and update.effective_user:
        try:
            await context.bot.send_message(update.effective_chat.id, t(_telegram_lang(update), "error"))
        except Exception:  # noqa: BLE001
            pass


def register_handlers(application: Application) -> None:
    """Attach every handler (private chats only)."""
    private = filters.ChatType.PRIVATE
    commands = {
        "start": cmd_start,
        "restart": cmd_restart,
        "cancel": cmd_cancel,
        "language": cmd_language,
        "history": cmd_history,
        "privacy": cmd_privacy,
        "help": cmd_help,
        "deletemydata": cmd_deletemydata,
        "stats": cmd_stats,
    }
    for name, fn in commands.items():
        application.add_handler(CommandHandler(name, fn, filters=private))
    application.add_handler(CallbackQueryHandler(on_callback))
    application.add_handler(MessageHandler(private & filters.TEXT & ~filters.COMMAND, on_text))
    application.add_error_handler(on_error)
