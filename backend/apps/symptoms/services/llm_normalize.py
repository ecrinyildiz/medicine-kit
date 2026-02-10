from typing import Dict, List
from .lang_detect import detect_language

CATEGORY_MAP = {
    "PAIN_FEVER": ["FEVER", "HEADACHE", "BODY_ACHES"],
    "COLD_FLU": ["COUGH", "SORE_THROAT", "RUNNY_NOSE", "NASAL_CONGESTION", "FEVER"],
    "GI_SUPPORT": ["NAUSEA", "VOMITING", "DIARRHEA"],
}


def _infer_categories(symptoms: List[str]) -> List[str]:
    cats = []
    for cat, sym_list in CATEGORY_MAP.items():
        if any(s in symptoms for s in sym_list):
            cats.append(cat)
    return sorted(set(cats))


def normalize_llm_frame(
    *,
    llm_frame: Dict,
    input_text: str,
    severity: int,
    duration_hours: int | None,
    measurements: Dict,
) -> Dict:
    """
    Enriches partial LLM outputs into a full SymptomFrame-like dict.
    Deterministic fields stay deterministic.
    """

    # ---- symptoms ----
    symptoms = llm_frame.get("symptoms") or []
    if not isinstance(symptoms, list):
        symptoms = []
    symptoms = sorted({str(s) for s in symptoms})

    # ---- language (deterministic from input_text) ----
    lang = llm_frame.get("language") or "unknown"
    if lang == "unknown":
        lang = detect_language(input_text or "")

    # ---- deterministic confidence ----
    overall_conf = 0.85 if symptoms else 0.2

    return {
        "language": lang,
        "symptoms": symptoms,
        "severity": int(llm_frame.get("severity", severity)),
        "duration_hours": int(llm_frame.get("duration_hours", duration_hours or 0)),
        "measurements": llm_frame.get("measurements") or (measurements or {}),
        "categories": llm_frame.get("categories") or _infer_categories(symptoms),
        "red_flags": llm_frame.get("red_flags") or [],
        "clarifying_questions": llm_frame.get("clarifying_questions") or [],
        "confidence": llm_frame.get("confidence") or {"overall": overall_conf},
        "notes": llm_frame.get("notes") or "",
        "parser": "llm",
    }
