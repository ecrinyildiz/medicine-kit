import pytest
from apps.symptoms.services.fallback_parser import parse_to_symptom_frame

pytestmark = pytest.mark.django_db


def test_tr_and_en_equivalence():
    """
    Turkish and English inputs expressing the same symptoms
    must produce identical symptom and category outputs.
    """
    tr = parse_to_symptom_frame(
        "ateşim var ve başım ağrıyor",
        severity=2,
        duration_hours=24,
        measurements={},
    )

    en = parse_to_symptom_frame(
        "i have a fever and a headache",
        severity=2,
        duration_hours=24,
        measurements={},
    )

    assert tr["symptoms"] == en["symptoms"]
    assert tr["categories"] == en["categories"]


def test_mixed_language_equivalence():
    """
    Mixed-language input must normalize to the same output
    as a clean single-language input.
    """
    mixed = parse_to_symptom_frame(
        "ateşim var fever ve headache",
        severity=2,
        duration_hours=24,
        measurements={},
    )

    pure_en = parse_to_symptom_frame(
        "i have a fever and a headache",
        severity=2,
        duration_hours=24,
        measurements={},
    )

    assert mixed["symptoms"] == pure_en["symptoms"]
    assert mixed["categories"] == pure_en["categories"]
