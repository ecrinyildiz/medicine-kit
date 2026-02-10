from django.urls import path
from .views import SymptomSessionCreateView, SymptomSessionDetailView

urlpatterns = [
    path("sessions/", SymptomSessionCreateView.as_view(), name="symptom-session-create"),
    path("sessions/<uuid:session_id>/", SymptomSessionDetailView.as_view(), name="symptom-session-detail"),
]
