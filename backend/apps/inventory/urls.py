from rest_framework.routers import DefaultRouter
from .views import UserMedicationItemViewSet

router = DefaultRouter()
router.register(r"items", UserMedicationItemViewSet, basename="inventory-items")

urlpatterns = router.urls
