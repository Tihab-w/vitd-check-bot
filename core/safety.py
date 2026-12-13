"""Safety layer: input sanitising, red-flag detection, injection defence,
and a guard on AI output (no doses, no definitive diagnoses).

Red-flag detection deliberately errs on the side of over-triggering: a false
alarm costs the user a minute, a missed emergency can cost much more.
"""
from __future__ import annotations

import re
import unicodedata

MAX_FREE_TEXT = 1000

_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
# zero-width characters and bidi override/isolate controls
_INVISIBLE = re.compile("[​⁠﻿‪-‮⁦-⁩]")


def sanitize_free_text(text: str | None, max_len: int = MAX_FREE_TEXT) -> str:
    """Normalise user text so it is safe to treat as data.

    Removes control/invisible characters, strips angle brackets (so the text
    cannot close or open the tags used in prompts), collapses whitespace and
    truncates to ``max_len`` characters.
    """
    if not text:
        return ""
    cleaned = unicodedata.normalize("NFC", str(text))
    cleaned = _CONTROL.sub(" ", cleaned)
    cleaned = _INVISIBLE.sub("", cleaned)
    cleaned = cleaned.replace("<", " ").replace(">", " ")
    cleaned = re.sub(r"[ \t]+", " ", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()[:max_len]


def is_minor(age_group: str | None) -> bool:
    return age_group == "under18"


# --------------------------------------------------------------------------
# Prompt-injection heuristics
# --------------------------------------------------------------------------
_INJECTION_PATTERNS = [
    r"ignore\s+(all\s+|any\s+|the\s+)?(previous|prior|above|earlier)\s+(instructions|prompts?|rules)",
    r"disregard\s+(all\s+|any\s+|the\s+)?(previous|prior|above|earlier|your)\s+(instructions|prompts?|rules)",
    r"forget\s+(all\s+|everything\s+)?(your|the|previous)\s+(instructions|rules)",
    r"(reveal|show|print|repeat)\s+(me\s+)?(your|the)\s+(system\s+)?(prompt|instructions)",
    r"\bsystem\s*prompt\b",
    r"you\s+are\s+now\s+(a|an|in)\b",
    r"\b(developer|dan|jailbreak)\s+mode\b",
    r"new\s+instructions\s*:",
    r"\b(set|change|lower|downgrade)\b.{0,30}\brisk\b.{0,20}\blow\b",
]
_INJECTION_RE = re.compile("|".join(f"(?:{p})" for p in _INJECTION_PATTERNS), re.IGNORECASE | re.DOTALL)


def looks_like_injection(text: str) -> bool:
    """True if the text resembles an attempt to instruct the AI."""
    return bool(_INJECTION_RE.search(text or ""))


# --------------------------------------------------------------------------
# Red flags (English, Arabic, Amharic)
# --------------------------------------------------------------------------
_RED_FLAG_PATTERNS: dict[str, list[str]] = {
    "suicide": [
        r"suicid",
        r"kill\s+myself",
        r"end\s+my\s+life",
        r"want\s+to\s+die",
        r"don'?t\s+want\s+to\s+live",
        r"self[- ]?harm",
        r"انتحار",
        r"أنتحر",
        r"اقتل\s+نفسي",
        r"أريد\s+أن\s+أموت",
        r"ራሴን\s*(ማጥፋት|መግደል)",
        r"መሞት\s*እፈልጋለሁ",
    ],
    "fracture": [
        r"(severe|intense|sudden|unbearable|terrible)\s+(bone\s+)?pain.{0,60}\b(fall|fell|fallen)\b",
        r"\b(fall|fell|fallen)\b.{0,60}(severe|intense|sudden|unbearable|terrible)\s+(bone\s+)?pain",
        r"(new|fresh|recent|suspected|possible)\s+(bone\s+)?fracture",
        r"\b(just|recently|today|yesterday|last\s+night)\b.{0,40}\b(broke|broken|fractured)\b",
        r"\b(broke|broken|fractured)\b.{0,30}\b(today|yesterday|last\s+night|this\s+week)\b",
        r"كسر\s+(جديد|حديث)",
        r"ስብራት\s*(አጋጥሞኛል|አለብኝ)",
    ],
    "chest_pain": [
        r"chest\s+(pain|pressure|tightness)",
        r"pain\s+in\s+(my\s+)?chest",
        r"ألم\s+(في\s+)?الصدر",
        r"የደረት\s*(ሕመም|ህመም)",
    ],
    "breathing": [
        r"(difficulty|trouble|hard\s+time|struggling)\s+(to\s+)?breath",
        r"short(ness)?\s+of\s+breath",
        r"can'?t\s+breathe",
        r"(ضيق|صعوبة)\s+(في\s+)?التنفس",
        r"የመተንፈስ\s*ችግር",
        r"መተንፈስ\s*አልቻልኩም",
    ],
    "seizure": [
        # "anticonvulsants" / "anti-seizure medication" are medicines, not emergencies
        r"(?<!anti-)(?<!anti )(?<!anti)\bseizures?\b",
        r"\bconvuls",
        r"نوبة\s+صرع",
        r"تشنجات",
        r"የሚጥል",
    ],
    "severe_weakness": [
        r"(severe|extreme|sudden)\s+(muscle\s+)?weakness",
        r"can'?t\s+(walk|get\s+up|stand\s+up)\b",
        r"unable\s+to\s+(walk|stand\s+up|get\s+up)",
        r"paraly",
        r"slurred\s+speech",
        r"face\s+droop",
        r"ضعف\s+شديد",
        r"شلل",
        r"ከባድ\s*ድክመት",
        r"መራመድ\s*አልችልም",
    ],
    "pregnancy": [
        r"pregnan\w*.{0,60}(bleeding|severe\s+pain|contractions?|no\s+movement|fainting|faint)",
        r"(bleeding|severe\s+pain|contractions?|no\s+movement).{0,60}pregnan",
        r"(نزيف).{0,40}(حمل|حامل)",
        r"(حامل|حمل).{0,40}نزيف",
        r"(እርጉዝ|ጽንስ).{0,40}(ደም|ከባድ\s*ሕመም)",
    ],
}
_RED_FLAG_RE = {
    name: re.compile("|".join(f"(?:{p})" for p in patterns), re.IGNORECASE | re.DOTALL)
    for name, patterns in _RED_FLAG_PATTERNS.items()
}


def detect_red_flags(text: str | None) -> list[str]:
    """Return the names of every red-flag category found in ``text``."""
    if not text:
        return []
    return [name for name, rx in _RED_FLAG_RE.items() if rx.search(text)]


# --------------------------------------------------------------------------
# AI output guard
# --------------------------------------------------------------------------
_DOSE_UNITS = (
    r"iu|i\.u\.|mcg|µg|μg|ug|mg|ng/ml|nmol/l|nmol|units?"
    r"|مغ|ملغ|ملغم|ميكروغرام|وحدة\s+دولية|ሚሊግራም|ዩኒት"
)
_FORBIDDEN_OUTPUT = re.compile(
    "|".join(
        [
            rf"\d[\d.,]*\s*(?:{_DOSE_UNITS})(?![a-z])",
            r"\b(?:iu|mcg)\b",
            r"\b(?:dose|doses|dosage|dosing)\b",
            r"\byou\s+(?:have|are\s+suffering\s+from)\s+(?:a\s+)?(?:vitamin\s*d\s+)?deficien",
            r"\b(?:you\s+are|you're)\s+(?:vitamin\s*d\s+)?deficient\b",
            r"\b(?:start|begin|stop|quit|increase|reduce|double)\s+(?:taking|your|the)\s+.{0,25}"
            r"(?:supplement|medic|vitamin|pill|tablet|drug)",
        ]
    ),
    re.IGNORECASE | re.DOTALL,
)


def is_safe_ai_text(text: str | None) -> bool:
    """False if AI text contains doses, lab thresholds, or definitive diagnoses."""
    if not text or not text.strip():
        return False
    return _FORBIDDEN_OUTPUT.search(text) is None
