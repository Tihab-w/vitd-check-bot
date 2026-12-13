"""Option keys for every question. Labels live in core/i18n.py, weights in config/."""

AGE_GROUPS = ["under18", "18-29", "30-49", "50-64", "65+"]
SEX_OPTIONS = ["female", "male", "prefer_not"]
YES_NO = ["yes", "no"]

SYMPTOMS = [
    "fatigue",
    "bone_pain",
    "muscle_weakness",
    "frequent_infections",
    "low_mood",
    "hair_loss",
    "slow_wound_healing",
    "back_pain",
    "none",
]

LIFESTYLE = [
    "low_sun",
    "indoors",
    "covered_clothing",
    "sunscreen",
    "low_diet",
    "no_supplements",
]

RISK_FACTORS = [
    "dark_skin",
    "age_65",
    "obesity",
    "far_from_equator",
    "kidney_liver",
    "malabsorption",
    "steroids_anticonvulsants",
    "fractures_osteoporosis",
    "previous_low_vitd",
]

# Conversation step name -> list of option keys
CHECKBOX_STEPS = {
    "symptoms": SYMPTOMS,
    "lifestyle": LIFESTYLE,
    "risk": RISK_FACTORS,
}

# Conversation step name -> field name inside the stored answers dict
ANSWER_FIELD = {
    "symptoms": "symptoms",
    "lifestyle": "lifestyle",
    "risk": "risk_factors",
}

# Options that clear all other selections in a step
EXCLUSIVE = {"symptoms": "none"}

LEVELS = ("LOW", "MODERATE", "HIGH")
