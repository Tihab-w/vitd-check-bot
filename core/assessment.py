"""Orchestrates one assessment: sanitise -> red flags -> rules -> AI -> message."""
from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from typing import Any, Mapping

from core.ai import Analyzer, AIResult
from core.i18n import option_label, t
from core.safety import (
    detect_red_flags,
    is_minor,
    is_safe_ai_text,
    looks_like_injection,
    sanitize_free_text,
)
from core.scoring import ScoreResult, max_level, score_answers

log = logging.getLogger(__name__)


@dataclass
class AssessmentResult:
    """Everything needed to render the final message and store the result."""

    level: str = "LOW"
    rule_level: str = "LOW"
    score: float = 0.0
    contributors: list[str] = field(default_factory=list)
    extra_factors: list[str] = field(default_factory=list)
    explanation: str | None = None
    red_flag: bool = False
    red_flags: list[str] = field(default_factory=list)
    used_ai: bool = False
    minor: bool = False
    pregnant: bool = False


def escape_md(text: str) -> str:
    """Escape characters that are special in Telegram legacy Markdown."""
    return re.sub(r"([_*`\[])", r"\\\1", text)


async def run_assessment(
    answers: Mapping[str, Any],
    free_text: str | None,
    lang: str,
    analyzer: Analyzer | None,
) -> AssessmentResult:
    """Run the full hybrid assessment.

    * Red flags in the free text stop everything (keywords first, then the AI check).
    * The rule-based level is a floor: the AI may raise it, never lower it.
    * AI text is shown only if it passes the output guard.
    """
    clean = sanitize_free_text(free_text)
    minor = is_minor(answers.get("age_group"))
    pregnant = answers.get("pregnant") == "yes"

    flags = detect_red_flags(clean)
    if flags:
        return AssessmentResult(red_flag=True, red_flags=flags, minor=minor, pregnant=pregnant)

    score: ScoreResult = score_answers(answers)
    result = AssessmentResult(
        level=score.level,
        rule_level=score.level,
        score=score.total,
        contributors=list(score.contributors),
        minor=minor,
        pregnant=pregnant,
    )

    if analyzer is None:
        return result

    # Text that tries to instruct the AI is never forwarded to it.
    ai_text = "" if looks_like_injection(clean) else clean
    ai: AIResult | None = await analyzer(answers, ai_text, score, lang)
    if ai is None:
        return result

    if ai.red_flag:
        result.red_flag = True
        result.red_flags = ["ai"]
        return result

    result.used_ai = True
    result.level = max_level(score.level, ai.suggested_level)
    if is_safe_ai_text(ai.explanation):
        result.explanation = ai.explanation
    extras = [x for x in ai.extra_symptoms + ai.extra_risk_factors if is_safe_ai_text(x)]
    result.extra_factors = extras[:6]
    return result


def format_result_message(result: AssessmentResult, lang: str) -> str:
    """Build the final Markdown message (always contains level, recommendation, tips, disclaimer)."""
    parts: list[str] = [t(lang, "result_title"), t(lang, f"risk_{result.level}")]

    if result.contributors:
        bullets = "\n".join(f"• {option_label(lang, k)}" for k in result.contributors[:5])
        parts.append(f"{t(lang, 'factors_title')}\n{bullets}")
    if result.extra_factors:
        bullets = "\n".join(f"• {escape_md(x)}" for x in result.extra_factors)
        parts.append(f"{t(lang, 'extra_title')}\n{bullets}")

    if result.explanation:
        parts.append(f"{t(lang, 'why_title')}\n{escape_md(result.explanation)}")
    else:
        parts.append(t(lang, "ai_fallback"))

    parts.append(f"{t(lang, 'rec_title')}\n{t(lang, f'rec_{result.level}')}")
    parts.append(f"{t(lang, 'tips_title')}\n{t(lang, 'tips')}")
    if result.minor:
        parts.append(t(lang, "minor_notice"))
    if result.pregnant:
        parts.append(t(lang, "pregnancy_notice"))
    parts.append(t(lang, "disclaimer"))
    return "\n\n".join(parts)
