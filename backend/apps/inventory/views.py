from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import UserMedicationItem
from .serializers import UserMedicationItemReadSerializer, UserMedicationItemWriteSerializer


class UserMedicationItemViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            UserMedicationItem.objects
            .filter(user=self.request.user, deleted_at__isnull=True)
            .prefetch_related("substances", "categories")
            .order_by("custom_name")
        )

    def get_serializer_class(self):
        if self.action in ("list", "retrieve"):
            return UserMedicationItemReadSerializer
        return UserMedicationItemWriteSerializer

    def perform_destroy(self, instance: UserMedicationItem):
        # Soft delete
        instance.soft_delete()
