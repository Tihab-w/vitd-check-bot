"""Pure questionnaire state-machine logic (no Telegram imports, fully testable)."""
from __future__ import annotations

from typing import Any, MutableMapping

from core.questions import ANSWER_FIELD, CHECKBOX_STEPS, EXCLUSIVE

# Steps that come after language + consent.
BASE_STEPS = ["age", "sex", "country", "pregnant", "symptoms", "lifestyle", "risk", "freetext"]
CHECKBOX = set(CHECKBOX_STEPS)


def step_order(answers: MutableMapping[str, Any]) -> list[str]:
    """Ordered list of applicable steps.

    'pregnant' is asked only when sex is female or left unspecified.
    """
    steps = list(BASE_STEPS)
    if answers.get("sex") == "male":
        steps.remove("pregnant")
    return steps


def next_step(current: str, answers: MutableMapping[str, Any]) -> str | None:
    """Step after ``current`` or None when the questionnaire is finished."""
    steps = step_order(answers)
    if current not in steps:
        # e.g. 'sex' answered, 'pregnant' not applicable -> continue from the nearest later step
        later = [s for s in BASE_STEPS[BASE_STEPS.index(current) + 1 :] if s in steps] if current in BASE_STEPS else []
        return later[0] if later else None
    i = steps.index(current)
    return steps[i + 1] if i + 1 < len(steps) else None


def prev_step(current: str, answers: MutableMapping[str, Any]) -> str | None:
    """Step before ``current`` or None if it is the first one."""
    steps = step_order(answers)
    if current not in steps:
        return None
    i = steps.index(current)
    return steps[i - 1] if i > 0 else None


def toggle_option(answers: MutableMapping[str, Any], step: str, key: str) -> list[str]:
    """Toggle ``key`` in a checkbox step and return the new selection.

    Honors exclusive options ('none' clears everything else and vice versa).
    Unknown keys are ignored.
    """
    if step not in CHECKBOX_STEPS or key not in CHECKBOX_STEPS[step]:
        return list(answers.get(ANSWER_FIELD.get(step, ""), []) or [])
    field = ANSWER_FIELD[step]
    selected: list[str] = list(answers.get(field) or [])
    exclusive = EXCLUSIVE.get(step)
    if key in selected:
        selected.remove(key)
    elif exclusive and key == exclusive:
        selected = [key]
    else:
        if exclusive in selected:
            selected.remove(exclusive)
        selected.append(key)
    answers[field] = selected
    return selected


def selected_for(answers: MutableMapping[str, Any], step: str) -> list[str]:
    """Current selection for a checkbox step."""
    return list(answers.get(ANSWER_FIELD.get(step, ""), []) or [])
