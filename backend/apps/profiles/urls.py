from django.urls import path
from .views import (
    ProfileMeView,
    AllergyCreateView,
    AllergyDeleteView,
    ConditionCreateView,
    ConditionDeleteView,
)

urlpatterns = [
    path("", ProfileMeView.as_view(), name="profile-me"),

    path("allergies/", AllergyCreateView.as_view(), name="profile-allergy-create"),
    path("allergies/<uuid:allergy_id>/", AllergyDeleteView.as_view(), name="profile-allergy-delete"),

    path("conditions/", ConditionCreateView.as_view(), name="profile-condition-create"),
    path("conditions/<uuid:link_id>/", ConditionDeleteView.as_view(), name="profile-condition-delete"),
]
