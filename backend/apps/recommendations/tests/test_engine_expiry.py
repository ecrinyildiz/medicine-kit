import pytest
from datetime import date

pytestmark = pytest.mark.django_db

def test_engine_excludes_expired_items(
    recommendation_engine,
    session,
    profile,
    inventory_valid,
    inventory_expired,
):
    results = recommendation_engine(
        session=session,
        profile=profile,
        inventory=[inventory_valid, inventory_expired],
    )

    # RecommendationResult item_id alanı var mı? Genelde var.
    returned_item_ids = [str(r.item_id) if hasattr(r, "item_id") else str(r.item.id) for r in results]

    assert str(inventory_valid.id) in returned_item_ids
    assert str(inventory_expired.id) not in returned_item_ids
    assert inventory_expired.expires_at < date.today()  # gerçekten expired mı?

