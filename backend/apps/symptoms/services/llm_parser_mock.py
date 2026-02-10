from typing import Dict
from .llm_exceptions import LLMParseError


def parse_with_llm(
    *,
    input_text: str,
    severity: int,
    duration_hours: int | None,
    measurements: Dict,
) -> Dict:
    """
    Deterministic MOCK LLM parser.

    Used when no real LLM provider is configured.
    """

    text = (input_text or "").lower()

    # simulate hard failure
    if "llm_fail" in text:
        raise LLMParseError("Mock LLM failure")

    symptoms = []
    categories = []

    if "fever" in text or "ateş" in text:
        symptoms.append("FEVER")
        categories.append("PAIN_FEVER")

    if "headache" in text or "baş" in text:
        symptoms.append("HEADACHE")
        categories.append("PAIN_FEVER")

    return {
        "language": "unknown",
        "symptoms": symptoms,
        "severity": severity,
        "duration_hours": duration_hours or 0,
        "measurements": measurements or {},
        "categories": sorted(set(categories)),
        "red_flags": [],
        "clarifying_questions": [],
        "confidence": {
            "overall": 0.9 if symptoms else 0.2,
        },
        "parser": "llm",
    }
