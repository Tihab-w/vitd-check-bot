import copy

import pytest

from core.scoring import load_weights, max_level, score_answers, validate_weights


def test_default_weights_are_valid():
    validate_weights(load_weights())


def test_empty_answers_are_low():
    r = score_answers({})
    assert r.level == "LOW" and r.total == 0 and r.contributors == []


def test_none_symptom_scores_zero():
    assert score_answers({"symptoms": ["none"]}).total == 0


def test_threshold_boundaries():
    # moderate threshold is 4, high is 9 in the default config
    assert score_answers({"symptoms": ["bone_pain", "fatigue"]}).level == "LOW"  # 3
    assert score_answers({"symptoms": ["bone_pain", "muscle_weakness"]}).level == "MODERATE"  # 4
    all_symptoms = ["fatigue", "bone_pain", "muscle_weakness", "frequent_infections", "low_mood",
                    "hair_loss", "slow_wound_healing", "back_pain"]
    assert score_answers({"symptoms": all_symptoms}).level == "HIGH"  # 10


def test_min_level_rule_previous_low_vitd():
    r = score_answers({"risk_factors": ["previous_low_vitd"]})  # score 3 -> LOW by points
    assert r.total == 3 and r.level == "MODERATE"


def test_min_level_rule_malabsorption():
    assert score_answers({"risk_factors": ["malabsorption"]}).level == "MODERATE"


def test_age_group_65_counts_once():
    from_group = score_answers({"age_group": "65+"})
    both = score_answers({"age_group": "65+", "risk_factors": ["age_65"]})
    assert from_group.total == both.total == 2


def test_pregnancy_adds_weight():
    assert score_answers({"pregnant": "yes"}).total == 1
    assert score_answers({"pregnant": "no"}).total == 0


def test_unknown_keys_are_ignored():
    assert score_answers({"symptoms": ["made_up"], "lifestyle": ["nope"]}).total == 0


def test_duplicates_counted_once():
    assert score_answers({"symptoms": ["fatigue", "fatigue"]}).total == 1


def test_contributors_sorted_by_weight():
    r = score_answers({"symptoms": ["fatigue"], "risk_factors": ["malabsorption"], "lifestyle": ["low_sun"]})
    assert r.contributors == ["malabsorption", "low_sun", "fatigue"]


def test_custom_weights_change_outcome():
    w = copy.deepcopy(load_weights())
    w["symptoms"]["fatigue"] = 20
    assert score_answers({"symptoms": ["fatigue"]}, w).level == "HIGH"


def test_max_level_never_lowers():
    assert max_level("HIGH", "LOW") == "HIGH"
    assert max_level("LOW", "MODERATE") == "MODERATE"
    assert max_level("MODERATE", "MODERATE") == "MODERATE"


@pytest.mark.parametrize(
    "mutate",
    [
        lambda w: w.pop("thresholds"),
        lambda w: w["thresholds"].update(moderate=10, high=5),
        lambda w: w["symptoms"].update(fatigue=-1),
        lambda w: w.pop("lifestyle"),
        lambda w: w["min_level_rules"].append({"any_of": ["x"], "min_level": "EXTREME"}),
    ],
)
def test_validate_weights_rejects_bad_config(mutate):
    w = copy.deepcopy(load_weights())
    mutate(w)
    with pytest.raises(ValueError):
        validate_weights(w)
