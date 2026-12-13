"""Deterministic, weighted risk scoring. No AI involved here.

Weights live in config/scoring_weights.json so a clinician can adjust them
without touching code.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any, Mapping

from core.questions import LEVELS

DEFAULT_WEIGHTS_PATH = Path(__file__).resolve().parent.parent / "config" / "scoring_weights.json"
_CATEGORIES = (
    ("symptoms", "symptoms"),
    ("lifestyle", "lifestyle"),
    ("risk_factors", "risk_factors"),
)


@dataclass(frozen=True)
class ScoreResult:
    """Outcome of the rule-based scoring."""

    total: float
    level: str
    contributors: list[str]  # option keys, highest weight first
    breakdown: dict[str, float]


def validate_weights(weights: Mapping[str, Any]) -> None:
    """Raise ValueError if the weights structure is unusable."""
    thresholds = weights.get("thresholds")
    if not isinstance(thresholds, dict):
        raise ValueError("weights: missing 'thresholds'")
    try:
        moderate = float(thresholds["moderate"])
        high = float(thresholds["high"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("weights: thresholds need numeric 'moderate' and 'high'") from exc
    if not 0 <= moderate < high:
        raise ValueError("weights: require 0 <= moderate < high")
    for category, _ in _CATEGORIES:
        table = weights.get(category)
        if not isinstance(table, dict):
            raise ValueError(f"weights: missing category '{category}'")
        for key, value in table.items():
            if not isinstance(value, (int, float)) or value < 0:
                raise ValueError(f"weights: '{category}.{key}' must be a number >= 0")
    for rule in weights.get("min_level_rules", []):
        if rule.get("min_level") not in LEVELS:
            raise ValueError("weights: min_level_rules need min_level in LOW/MODERATE/HIGH")
        if not isinstance(rule.get("any_of"), list):
            raise ValueError("weights: min_level_rules need an 'any_of' list")


@lru_cache(maxsize=4)
def _load_cached(path_str: str) -> dict[str, Any]:
    with open(path_str, encoding="utf-8") as fh:
        data = json.load(fh)
    validate_weights(data)
    return data


def load_weights(path: str | os.PathLike[str] | None = None) -> dict[str, Any]:
    """Load and validate weights (cached). Honors SCORING_CONFIG env var."""
    chosen = path or os.getenv("SCORING_CONFIG") or DEFAULT_WEIGHTS_PATH
    return _load_cached(str(chosen))


def level_rank(level: str) -> int:
    return LEVELS.index(level)


def max_level(a: str, b: str) -> str:
    """Return the higher of two risk levels (the AI may raise but never lower)."""
    return a if level_rank(a) >= level_rank(b) else b


def score_answers(answers: Mapping[str, Any], weights: Mapping[str, Any] | None = None) -> ScoreResult:
    """Compute total score and risk level from questionnaire answers."""
    w = weights if weights is not None else load_weights()
    breakdown: dict[str, float] = {}

    for category, field in _CATEGORIES:
        table = w.get(category, {})
        selected = [k for k in (answers.get(field) or []) if k != "none"]
        for key in set(selected):
            weight = table.get(key)
            if weight:
                breakdown[key] = breakdown.get(key, 0.0) + float(weight)

    # Derived factors
    if answers.get("age_group") == "65+" and "age_65" not in breakdown:
        weight = w.get("risk_factors", {}).get("age_65", 0)
        if weight:
            breakdown["age_65"] = float(weight)
    if answers.get("pregnant") == "yes":
        weight = w.get("other", {}).get("pregnant_or_breastfeeding", 0)
        if weight:
            breakdown["pregnant_or_breastfeeding"] = float(weight)

    total = sum(breakdown.values())
    thresholds = w["thresholds"]
    if total >= float(thresholds["high"]):
        level = "HIGH"
    elif total >= float(thresholds["moderate"]):
        level = "MODERATE"
    else:
        level = "LOW"

    for rule in w.get("min_level_rules", []):
        if any(key in breakdown for key in rule["any_of"]):
            level = max_level(level, rule["min_level"])

    contributors = [k for k, _ in sorted(breakdown.items(), key=lambda kv: (-kv[1], kv[0]))]
    return ScoreResult(total=total, level=level, contributors=contributors, breakdown=breakdown)
