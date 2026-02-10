import pytest
from datetime import date, timedelta
from django.urls import reverse
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db


def _ensure_profile(user):
    from apps.profiles.models import UserProfile
    profile, _ = UserProfile.objects.get_or_create(user=user)
    return profile


def _make_category(key: str, label: str = "Label"):
    from apps.catalog.models import Category
    cat, _ = Category.objects.get_or_create(key=key, defaults={"label": label})
    return cat


def _make_item(*, user, name: str, category_key: str):
    from apps.inventory.models import UserMedicationItem

    cat = _make_category(category_key, label=category_key)

    item = UserMedicationItem.objects.create(
        user=user,
        custom_name=name,
        is_active=True,
        expires_at=date.today() + timedelta(days=30),
    )
    item.categories.add(cat)
    return item


def _make_session(*, user, triage_level: int, categories: list[str]):
    from apps.symptoms.models import SymptomSession

    return SymptomSession.objects.create(
        user=user,
        input_text="test input",
        severity=2,
        duration_hours=24,
        extracted={"categories": categories, "symptoms": ["FEVER"]},
        triage_level=triage_level,
    )


def test_generate_requires_auth():
    url = reverse("recommendations-generate")
    c = APIClient()

    # session_id invalid olsa bile önce auth kontrolü gelmeli
    resp = c.post(url, {"session_id": "00000000-0000-0000-0000-000000000000"}, format="json")
    assert resp.status_code in (401, 403)


def test_generate_returns_only_own_items(auth_client, user, other_user):
    """
    Ownership izolasyonu:
    - Aynı kategoriye sahip başka kullanıcı item'ı eklenirse,
      response sadece authenticated user'ın item'larını içermeli.
    """

    _ensure_profile(user)
    _ensure_profile(other_user)

    # same category for both
    my_item = _make_item(user=user, name="Mine", category_key="PAIN_FEVER")
    other_item = _make_item(user=other_user, name="OtherUserItem", category_key="PAIN_FEVER")

    session = _make_session(user=user, triage_level=0, categories=["PAIN_FEVER"])

    url = reverse("recommendations-generate")
    resp = auth_client.post(url, {"session_id": str(session.id)}, format="json")
    assert resp.status_code in (200, 201)

    # response shape from your earlier curl:
    # { run_id, session_id, triage_level, engine_version, items: [...] }
    items = resp.data.get("items", [])
    returned_ids = {it["item_id"] for it in items}

    assert str(my_item.id) in returned_ids
    assert str(other_item.id) not in returned_ids


def test_generate_hard_stops_on_high_triage(auth_client, user):
    """
    triage_level >= 3 => no recommendations
    """
    _ensure_profile(user)
    _make_item(user=user, name="Mine", category_key="PAIN_FEVER")

    session = _make_session(user=user, triage_level=3, categories=["PAIN_FEVER"])

    url = reverse("recommendations-generate")
    resp = auth_client.post(url, {"session_id": str(session.id)}, format="json")
    assert resp.status_code in (200, 201)

    assert resp.data.get("triage_level") == 3
    assert resp.data.get("items") == []
