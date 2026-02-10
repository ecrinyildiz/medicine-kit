import pytest
from apps.symptoms.services.parse_entrypoint import parse_symptoms

pytestmark = pytest.mark.django_db


def test_llm_success_path():
    frame = parse_symptoms(
        input_text="i have a fever",
        severity=2,
        duration_hours=24,
        measurements={},
    )

    assert frame["parser"] == "llm"
    assert "FEVER" in frame["symptoms"]


def test_llm_failure_falls_back():
    frame = parse_symptoms(
        input_text="llm_fail ateşim var",
        severity=2,
        duration_hours=24,
        measurements={},
    )

    assert frame["parser"] == "fallback"
    assert "FEVER" in frame["symptoms"]


def test_llm_low_confidence_rejected():
    frame = parse_symptoms(
        input_text="i feel weird",
        severity=1,
        duration_hours=12,
        measurements={},
    )

    assert frame["parser"] == "fallback"
