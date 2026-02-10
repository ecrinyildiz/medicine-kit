import re
from typing import Dict, List

from .lexicon import en, tr
from .lang_detect import detect_language, LEXICONS


CATEGORY_MAP = {
    "PAIN_FEVER": ["FEVER", "HEADACHE", "BODY_ACHES"],
    "COLD_FLU": ["COUGH", "SORE_THROAT", "RUNNY_NOSE", "NASAL_CONGESTION", "FEVER"],
    "GI_SUPPORT": ["NAUSEA", "VOMITING", "DIARRHEA"],
}


def parse_to_symptom_frame(
    input_text: str,
    severity: int,
    duration_hours: int | None,
    measurements: Dict,
) -> Dict:
    text = (input_text or "").lower()
    language = detect_language(text)
    lexicon = LEXICONS.get(language, en)

    symptoms: List[str] = []

    for code, patterns in lexicon.SYMPTOM_KEYWORDS.items():
        for pattern in patterns:
            if re.search(pattern, text):
                symptoms.append(code)
                break

    symptoms = sorted(set(symptoms))

    categories: List[str] = []
    for category, symptom_codes in CATEGORY_MAP.items():
        if any(s in symptoms for s in symptom_codes):
            categories.append(category)

    return {
        "language": language,
        "symptoms": symptoms,
        "severity": int(severity),
        "duration_hours": duration_hours if duration_hours is not None else 0,
        "measurements": measurements or {},
        "categories": sorted(set(categories)),
        "red_flags": [],
        "clarifying_questions": [],
        "confidence": {
            "overall": 0.40,
            "symptoms": 0.50,
            "duration": 0.30,
            "categories": 0.40,
        },
        "notes": "",
        "parser": "fallback",
    }
