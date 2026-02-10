SYMPTOM_KEYWORDS = {
    "FEVER": [r"\bfever\b", r"\bhigh temperature\b", r"\btemperature\b"],
    "COUGH": [r"\bcough\b"],
    "SORE_THROAT": [r"\bsore throat\b", r"\bthroat pain\b"],
    "RUNNY_NOSE": [r"\brunny nose\b"],
    "NASAL_CONGESTION": [r"\bnasal congestion\b", r"\bstuffy nose\b"],
    "HEADACHE": [r"\bheadache\b"],
    "NAUSEA": [r"\bnausea\b"],
    "VOMITING": [r"\bvomit\b", r"\bvomiting\b"],
    "DIARRHEA": [r"\bdiarrhea\b", r"\bloose stool\b"],
    "BODY_ACHES": [r"\bbody aches\b", r"\bmuscle pain\b"],
}

RED_FLAG_PATTERNS = [
    (r"\b(chest pain|pressure in chest|tightness in chest)\b", "HIGH"),
    (r"\b(shortness of breath|can't breathe|difficulty breathing)\b", "HIGH"),
]
