import re

from bot.flow import next_step, prev_step, selected_for, step_order, toggle_option
from core.i18n import LANGS, TEXT, option_label
from core.questions import AGE_GROUPS, LIFESTYLE, RISK_FACTORS, SYMPTOMS
from core.scoring import load_weights


# ---- flow ----------------------------------------------------------------------
def test_pregnancy_step_only_when_applicable():
    assert "pregnant" in step_order({"sex": "female"})
    assert "pregnant" in step_order({"sex": "prefer_not"})
    assert "pregnant" not in step_order({"sex": "male"})


def test_step_navigation():
    a = {"sex": "female"}
    assert next_step("age", a) == "sex"
    assert next_step("country", a) == "pregnant"
    assert next_step("freetext", a) is None
    assert prev_step("age", a) is None
    assert prev_step("symptoms", a) == "pregnant"
    assert prev_step("symptoms", {"sex": "male"}) == "country"


def test_toggle_adds_and_removes():
    a = {}
    assert toggle_option(a, "symptoms", "fatigue") == ["fatigue"]
    assert toggle_option(a, "symptoms", "fatigue") == []


def test_none_is_exclusive():
    a = {}
    toggle_option(a, "symptoms", "fatigue")
    toggle_option(a, "symptoms", "bone_pain")
    assert toggle_option(a, "symptoms", "none") == ["none"]
    assert toggle_option(a, "symptoms", "fatigue") == ["fatigue"]


def test_toggle_ignores_unknown_key_and_step():
    a = {}
    assert toggle_option(a, "symptoms", "bogus") == []
    assert toggle_option(a, "nonsense", "fatigue") == []


def test_checkbox_steps_write_expected_fields():
    a = {}
    toggle_option(a, "risk", "dark_skin")
    toggle_option(a, "lifestyle", "low_sun")
    assert a == {"risk_factors": ["dark_skin"], "lifestyle": ["low_sun"]}
    assert selected_for(a, "risk") == ["dark_skin"]


# ---- i18n / config consistency ---------------------------------------------------
def test_every_language_has_every_english_key():
    en = set(TEXT["en"])
    for lang in LANGS:
        assert set(TEXT[lang]) == en, (lang, en ^ set(TEXT[lang]))


def test_placeholders_match_english():
    ph = lambda s: sorted(re.findall(r"\{(\w+)\}", s))
    for lang in LANGS:
        for key, value in TEXT[lang].items():
            assert ph(value) == ph(TEXT["en"][key]), (lang, key)


def test_every_option_has_a_label_in_every_language():
    keys = SYMPTOMS + LIFESTYLE + RISK_FACTORS + ["pregnant_or_breastfeeding"]
    for lang in LANGS:
        for k in keys:
            assert option_label(lang, k) != f"opt_{k}", (lang, k)
        for age in AGE_GROUPS:
            assert TEXT[lang][f"age_{age}"]


def test_every_weight_key_is_a_real_option():
    w = load_weights()
    assert set(w["symptoms"]) <= set(SYMPTOMS)
    assert set(w["lifestyle"]) <= set(LIFESTYLE)
    assert set(w["risk_factors"]) <= set(RISK_FACTORS)
