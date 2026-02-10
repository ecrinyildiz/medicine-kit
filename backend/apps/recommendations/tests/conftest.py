import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from datetime import date, timedelta
import uuid
from django.db import models

pytestmark = pytest.mark.django_db


@pytest.fixture
def user():
    User = get_user_model()
    try:
        return User.objects.create_user(email="u1@example.com", password="pass1234")
    except TypeError:
        return User.objects.create_user(username="u1", password="pass1234")

@pytest.fixture
def other_user(django_user_model):
    User = django_user_model
    username_field = getattr(User, "USERNAME_FIELD", "username")

    kwargs = {"password": "pass1234"}

    if username_field == "email":
        kwargs["email"] = f"other_{uuid.uuid4().hex[:8]}@example.com"
    else:
        kwargs[username_field] = f"other_{uuid.uuid4().hex[:8]}"

    # Fill other required fields that have no default
    for field in User._meta.fields:
        name = field.name

        if name in ("id", "password", "last_login", "is_superuser", "is_staff", "is_active", "date_joined"):
            continue
        if name in kwargs:
            continue

        is_required = (not field.null) and (not field.blank) and (field.default is models.NOT_PROVIDED)

        if not is_required:
            continue

        # Minimal defaults by type
        internal = field.get_internal_type()
        if internal in ("CharField", "TextField", "EmailField", "SlugField"):
            kwargs[name] = "x"
        elif internal in ("IntegerField", "SmallIntegerField", "BigIntegerField", "PositiveIntegerField"):
            kwargs[name] = 0
        elif internal in ("BooleanField",):
            kwargs[name] = False
        else:
            # If we hit an unknown required field type, fail loudly with info
            raise RuntimeError(f"Required field '{name}' of type {internal} needs a default in other_user fixture")

    return User.objects.create_user(**kwargs)

@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def auth_client(api_client, user):
    from django.urls import reverse

    token_url = reverse("token_obtain_pair")  # -> /api/v1/auth/token/

    if getattr(user, "email", None):
        payload = {"email": user.email, "password": "pass1234"}
    else:
        payload = {"username": getattr(user, "username", "u1"), "password": "pass1234"}

    resp = api_client.post(token_url, payload, format="json")
    if resp.status_code != 200:
        raise RuntimeError(f"token obtain failed: status={resp.status_code} body={getattr(resp, 'data', None)}")

    access = resp.data.get("access")
    if not access:
        raise RuntimeError(f"token obtain response missing 'access': {resp.data}")

    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
    return api_client


@pytest.fixture
def recommendation_engine():
    """
    Returns the function generate_recommendations from services/engine.py
    """
    from apps.recommendations.services.engine import generate_recommendations
    return generate_recommendations


@pytest.fixture
def profile(user):
    from apps.profiles.models import UserProfile

    # En minimal profil. Sende alanlar farklıysa hata verebilir, onu görür görmez düzeltiriz.
    obj, _ = UserProfile.objects.get_or_create(user=user)
    return obj


@pytest.fixture
def session(user):
    from apps.symptoms.models import SymptomSession

    # input_text boş bile olsa engine çalışıyorsa iyi.
    return SymptomSession.objects.create(
        user=user,
        input_text="mild fever",
        severity=2,
        duration_hours=24,
        extracted={"categories": ["PAIN_FEVER"], "symptoms": ["FEVER"]},
        triage_level=0,
    )


@pytest.fixture
def category_pain_fever():
    from apps.catalog.models import Category
    obj, _ = Category.objects.get_or_create(key="PAIN_FEVER", defaults={"label": "Pain & Fever"})
    return obj


@pytest.fixture
def inventory_valid(user, category_pain_fever):
    from apps.inventory.models import UserMedicationItem
    item = UserMedicationItem.objects.create(
        user=user,
        custom_name="Valid Item",
        is_active=True,
        expires_at=date.today() + timedelta(days=30),
    )
    # sende M2M adı categories değilse hata alacağız ve düzeltiriz
    item.categories.add(category_pain_fever)
    return item


@pytest.fixture
def inventory_expired(user, category_pain_fever):
    from apps.inventory.models import UserMedicationItem
    item = UserMedicationItem.objects.create(
        user=user,
        custom_name="Expired Item",
        is_active=True,
        expires_at=date.today() - timedelta(days=1),
    )
    item.categories.add(category_pain_fever)
    return item