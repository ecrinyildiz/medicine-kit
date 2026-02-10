# apps/symptoms/services/lexicon/tr.py

SYMPTOM_KEYWORDS = {
    "FEVER": [
        r"\bateş\b",
        r"\bateşim\b",
        r"\bateşin\b",
        r"\bateşi\b",
        r"\bateşli\b",
        r"\byüksek ateş\b",
    ],
    "HEADACHE": [
        r"\bbaş ağrısı\b",
        r"\bbaşım ağrıyor\b",
        r"\bbaşım ağrıyo\b",
        r"\bbaş ağrım\b",
    ],
    "COUGH": [
        r"\böksürük\b",
        r"\böksürüyorum\b",
    ],
    "SORE_THROAT": [
        r"\bboğaz ağrısı\b",
        r"\bboğazım ağrıyor\b",
    ],
    "RUNNY_NOSE": [
        r"\bburun akıntısı\b",
        r"\bburnum akıyor\b",
    ],
    "NASAL_CONGESTION": [
        r"\bburun tıkanıklığı\b",
        r"\bburnum tıkalı\b",
    ],
    "BODY_ACHES": [
        r"\bkas ağrısı\b",
        r"\bvücut ağrısı\b",
        r"\bher yerim ağrıyor\b",
    ],
    "NAUSEA": [
        r"\bmide bulantısı\b",
        r"\bmidem bulanıyor\b",
    ],
    "VOMITING": [
        r"\bkusma\b",
        r"\bkusuyorum\b",
    ],
    "DIARRHEA": [
        r"\bishal\b",
        r"\bseyrek dışkı\b",
    ],
}


RED_FLAG_PATTERNS = [
    # HIGH severity
    (r"\bnefes darlığı\b", "HIGH"),
    (r"\bnefes alamıyorum\b", "HIGH"),
    (r"\bsolunum sıkıntısı\b", "HIGH"),
    (r"\bgöğüs ağrısı\b", "HIGH"),

    # MEDIUM severity (opsiyonel, ama önerilir)
    (r"\byüksek ateş\b", "MEDIUM"),
    (r"\b39 derece\b", "MEDIUM"),
]