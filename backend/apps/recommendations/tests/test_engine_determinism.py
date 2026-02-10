import pytest

pytestmark = pytest.mark.django_db

def test_engine_is_deterministic(
    recommendation_engine,
    session,
    profile,
    inventory_valid,
):
    r1 = recommendation_engine(session=session, profile=profile, inventory=[inventory_valid])
    r2 = recommendation_engine(session=session, profile=profile, inventory=[inventory_valid])

    # aynı sıra ve aynı skor beklentisi
    def norm(rs):
        out = []
        for r in rs:
            item_id = getattr(r, "item_id", None) or getattr(getattr(r, "item", None), "id", None)
            score = getattr(r, "score", None)
            reasons = getattr(r, "reasons", None)
            warnings = getattr(r, "warnings", None)
            out.append((str(item_id), score, reasons, warnings))
        return out

    assert norm(r1) == norm(r2)
