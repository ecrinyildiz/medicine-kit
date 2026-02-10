import pytest
from datetime import date

pytestmark = pytest.mark.django_db


def _create_allergy(profile, substance):
    """
    Create a UserAllergy row for the given profile/substance.
    This adapts to field name differences by introspecting the model.
    """
    AllergyModel = profile.allergies.model  # <class UserAllergy ...>

    # Collect field names
    field_names = {f.name for f in AllergyModel._meta.get_fields()}

    data = {}

    # profile fk field
    if "profile" in field_names:
        data["profile"] = profile
    elif "user_profile" in field_names:
        data["user_profile"] = profile
    elif "profile_id" in field_names:
        data["profile_id"] = profile.id
    elif "user_profile_id" in field_names:
        data["user_profile_id"] = profile.id
    else:
        raise RuntimeError(f"Cannot find profile FK field in {AllergyModel.__name__}: {sorted(field_names)}")

    # substance fk field
    if "substance" in field_names:
        data["substance"] = substance
    elif "substance_id" in field_names:
        data["substance_id"] = substance.id
    else:
        raise RuntimeError(f"Cannot find substance FK field in {AllergyModel.__name__}: {sorted(field_names)}")

    # optional severity (if required)
    if "severity" in field_names and "severity" not in data:
        # safe default
        data["severity"] = 1

    return AllergyModel.objects.create(**data)


def test_engine_blocks_allergy_conflict(
    recommendation_engine,
    session,
    profile,
    inventory_valid,
):
    """
    Given:
      - user has an allergy to a substance
      - inventory item contains that substance
    Expect:
      - item should NOT be recommended (v0 safest default)
        OR, if you keep "blocked items" feature, it should come back blocked=True.
    """

    from apps.catalog.models import Substance

    # Create a substance and attach it to the item
    s = Substance.objects.create(name="TestSubstance_Allergy")
    inventory_valid.substances.add(s)

    # Mark user allergic to that substance
    _create_allergy(profile, s)

    results = recommendation_engine(session=session, profile=profile, inventory=[inventory_valid])

    # v0 safest behavior: exclude allergy-conflicting items entirely
    returned_ids = [str(r.item.id) for r in results]
    assert str(inventory_valid.id) not in returned_ids, "Allergy-conflicting item must not be recommended"
