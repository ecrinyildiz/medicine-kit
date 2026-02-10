import pytest
from apps.symptoms.services.triage import compute_triage
from apps.symptoms.models import TriageLevel

pytestmark = pytest.mark.django_db


def test_triage_high_risk_tr_and_en_equivalence():
    """
    High-risk red flags must trigger the same triage level
    regardless of input language.
    """
    tr = compute_triage(
        "nefes darlığı var",
        severity=2,
        measurements={},
    )

    en = compute_triage(
        "shortness of breath",
        severity=2,
        measurements={},
    )

    assert tr["triage_level"] == en["triage_level"]
    assert tr["triage_level"] == TriageLevel.HIGH


def test_triage_mixed_language_high_risk():
    """
    Mixed-language red flags must still trigger HIGH triage.
    """
    mixed = compute_triage(
        "nefes darlığı var and i can't breathe",
        severity=2,
        measurements={},
    )

    assert mixed["triage_level"] == TriageLevel.HIGH
