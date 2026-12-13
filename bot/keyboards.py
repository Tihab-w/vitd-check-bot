"""Inline keyboards. Callback-data scheme (all < 64 bytes):

    l:<code>          language choice
    ok                consent
    a:<age> x:<sex> p:<yes|no>   single-choice answers
    t:<step>:<key>    toggle a checkbox option
    n:<step>          Next
    b:<step>          Back (from <step>)
    s:freetext        Skip free text
    r:resume r:restart
"""
from __future__ import annotations

from typing import Callable, Sequence

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from core.i18n import LANGS, option_label, t


def lang_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[InlineKeyboardButton(name, callback_data=f"l:{code}")] for code, name in LANGS.items()])


def consent_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[InlineKeyboardButton(t(lang, "consent_btn"), callback_data="ok")]])


def resume_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton(t(lang, "resume_btn"), callback_data="r:resume")],
            [InlineKeyboardButton(t(lang, "restart_btn"), callback_data="r:restart")],
        ]
    )


def _back_button(lang: str, step: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(t(lang, "back"), callback_data=f"b:{step}")


def choice_keyboard(
    lang: str,
    prefix: str,
    options: Sequence[str],
    labeler: Callable[[str], str],
    *,
    columns: int = 2,
    back_step: str | None = None,
) -> InlineKeyboardMarkup:
    """Single-choice buttons (one tap answers)."""
    buttons = [InlineKeyboardButton(labeler(o), callback_data=f"{prefix}:{o}") for o in options]
    rows = [buttons[i : i + columns] for i in range(0, len(buttons), columns)]
    if back_step:
        rows.append([_back_button(lang, back_step)])
    return InlineKeyboardMarkup(rows)


def checkbox_keyboard(lang: str, step: str, options: Sequence[str], selected: Sequence[str]) -> InlineKeyboardMarkup:
    """Toggle buttons with a check mark, plus Back / Next."""
    rows = [
        [
            InlineKeyboardButton(
                f"{'✅' if o in selected else '⬜'} {option_label(lang, o)}",
                callback_data=f"t:{step}:{o}",
            )
        ]
        for o in options
    ]
    rows.append([_back_button(lang, step), InlineKeyboardButton(t(lang, "next"), callback_data=f"n:{step}")])
    return InlineKeyboardMarkup(rows)


def nav_keyboard(lang: str, step: str, *, skip: bool = False) -> InlineKeyboardMarkup:
    """Back (and optionally Skip) for text-input steps."""
    row = [_back_button(lang, step)]
    if skip:
        row.append(InlineKeyboardButton(t(lang, "skip"), callback_data=f"s:{step}"))
    return InlineKeyboardMarkup([row])
