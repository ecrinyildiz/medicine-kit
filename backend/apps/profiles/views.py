from django.db import transaction
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import UserProfile, UserAllergy, UserCondition
from .serializers import (
    UserProfileSerializer,
    CreateAllergySerializer,
    CreateConditionSerializer,
)


class ProfileMeView(APIView):
    permission_classes = [IsAuthenticated]

    def _get_or_create_profile(self, user) -> UserProfile:
        profile, _ = UserProfile.objects.get_or_create(user=user)
        return profile

    def get(self, request):
        profile = self._get_or_create_profile(request.user)
        profile = (
            UserProfile.objects
            .filter(id=profile.id)
            .prefetch_related("allergies__substance", "conditions__condition")
            .get()
        )
        return Response(UserProfileSerializer(profile).data)

    def patch(self, request):
        profile = self._get_or_create_profile(request.user)
        serializer = UserProfileSerializer(profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        profile = (
            UserProfile.objects
            .filter(id=profile.id)
            .prefetch_related("allergies__substance", "conditions__condition")
            .get()
        )
        return Response(UserProfileSerializer(profile).data)


class AllergyCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        profile, _ = UserProfile.objects.get_or_create(user=request.user)

        ser = CreateAllergySerializer(data=request.data)
        ser.is_valid(raise_exception=True)

        substance_id = ser.validated_data["substance_id"]
        severity = ser.validated_data.get("severity", None)

        try:
            with transaction.atomic():
                allergy = UserAllergy.objects.create(
                    profile=profile,
                    substance_id=substance_id,
                    severity=severity,
                )
        except Exception:
            # Most common is unique constraint violation
            return Response(
                {"detail": "Allergy already exists for this substance."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {
                "id": str(allergy.id),
                "substance_id": str(allergy.substance_id),
                "severity": allergy.severity,
            },
            status=status.HTTP_201_CREATED,
        )


class AllergyDeleteView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, allergy_id):
        profile, _ = UserProfile.objects.get_or_create(user=request.user)

        deleted, _ = UserAllergy.objects.filter(id=allergy_id, profile=profile).delete()
        if deleted == 0:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

        return Response(status=status.HTTP_204_NO_CONTENT)


class ConditionCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        profile, _ = UserProfile.objects.get_or_create(user=request.user)

        ser = CreateConditionSerializer(data=request.data)
        ser.is_valid(raise_exception=True)

        condition_id = ser.validated_data["condition_id"]

        try:
            with transaction.atomic():
                link = UserCondition.objects.create(profile=profile, condition_id=condition_id)
        except Exception:
            return Response(
                {"detail": "Condition already exists on this profile."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {"id": str(link.id), "condition_id": str(link.condition_id)},
            status=status.HTTP_201_CREATED,
        )


class ConditionDeleteView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, link_id):
        profile, _ = UserProfile.objects.get_or_create(user=request.user)

        deleted, _ = UserCondition.objects.filter(id=link_id, profile=profile).delete()
        if deleted == 0:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

        return Response(status=status.HTTP_204_NO_CONTENT)
