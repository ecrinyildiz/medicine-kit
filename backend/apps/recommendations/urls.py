from django.urls import path
from .views import RecommendationGenerateView

urlpatterns = [
    path("generate/", RecommendationGenerateView.as_view(), name="recommendations-generate"),
]
