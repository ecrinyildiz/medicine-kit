import pytest

pytestmark = pytest.mark.django_db


def test_llm_minimal_output_is_normalized_and_used(monkeypatch):
    """
    If provider returns minimal JSON (symptoms only),
    we should normalize it into a full frame and accept it (parser == 'llm').
    """
    from apps.symptoms.services import parse_entrypoint

    def fake_llm(**kwargs):
        return {"symptoms": ["FEVER", "HEADACHE"]}

    # patch parse_with_llm used inside parse_entrypoint
    monkeypatch.setattr(parse_entrypoint, "parse_with_llm", fake_llm)

    frame = parse_entrypoint.parse_symptoms(
        input_text="ateşim var ve başım ağrıyor",
        severity=2,
        duration_hours=24,
        measurements={"temperature_c": 38.5},
    )

    assert frame["parser"] == "llm"
    assert frame["symptoms"] == ["FEVER", "HEADACHE"]
    assert "confidence" in frame and frame["confidence"]["overall"] >= 0.5
    assert "categories" in frame and isinstance(frame["categories"], list)
