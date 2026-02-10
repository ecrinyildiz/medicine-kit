from apps.symptoms.services.fallback_parser import parse_to_symptom_frame


def test_tr_and_en_equivalence():
    tr = parse_to_symptom_frame("ateşim var ve başım ağrıyor", 2, 24, {})
    en = parse_to_symptom_frame("i have a fever and a headache", 2, 24, {})

    assert tr["symptoms"] == en["symptoms"]
    assert tr["categories"] == en["categories"]
