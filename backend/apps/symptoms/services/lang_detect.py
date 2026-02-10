import re
from .lexicon import en, tr


LEXICONS = {
    "en": en,
    "tr": tr,
}


def detect_language(text: str) -> str:
    """
    Detect language by lexicon match score.
    Deterministic and robust for mixed-language inputs.
    """
    text = (text or "").lower()

    scores = {lang: 0 for lang in LEXICONS}

    for lang, lex in LEXICONS.items():
        for patterns in lex.SYMPTOM_KEYWORDS.values():
            for p in patterns:
                if re.search(p, text):
                    scores[lang] += 1

        for p, _ in getattr(lex, "RED_FLAG_PATTERNS", []):
            if re.search(p, text):
                scores[lang] += 1

    # choose best match
    best = max(scores, key=scores.get)

    # tie or no signal → default en
    if scores[best] == 0:
        return "en"

    return best
