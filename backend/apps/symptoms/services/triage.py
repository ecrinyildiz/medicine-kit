import re
from typing import Dict, List, Tuple

from apps.symptoms.models import TriageLevel
from .lexicon import en, tr
from .lang_detect import detect_language, LEXICONS


def compute_triage(input_text: str, severity: int, measurements: Dict) -> Dict:
    text = (input_text or "").lower()
    language = detect_language(text)
    lexicon = LEXICONS.get(language, en)

    red_flags: List[str] = []
    triage_level = TriageLevel.NONE

    for pattern, level in lexicon.RED_FLAG_PATTERNS:
        if re.search(pattern, text):
            red_flags.append(pattern)
            triage_level = max(triage_level, getattr(TriageLevel, level))

    # Measurement-based triage (MVP)
    temperature = measurements.get("temperature_c")
    if isinstance(temperature, (int, float)):
        if temperature >= 40.0:
            triage_level = max(triage_level, TriageLevel.HIGH)
        elif temperature >= 39.0:
            triage_level = max(triage_level, TriageLevel.MEDIUM)

    # User-reported severity contributes
    if severity >= 5:
        triage_level = max(triage_level, TriageLevel.MEDIUM)

    return {
        "triage_level": int(triage_level),
        "red_flags": red_flags,
    }
