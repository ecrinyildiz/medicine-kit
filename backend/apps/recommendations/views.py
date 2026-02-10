from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.symptoms.models import SymptomSession
from apps.inventory.models import UserMedicationItem
from apps.profiles.models import UserProfile
from apps.recommendations.models import RecommendationItem
from apps.recommendations.serializers import RecommendationGenerateSerializer
from apps.recommendations.services.engine import generate_recommendations
from apps.recommendations.services.persist import persist_run


def _profile_snapshot(profile: UserProfile) -> dict:
    allergies = [
        {
            "substance_id": str(a.substance_id),
            "substance_name": a.substance.name,
            "severity": a.severity,
        }
        for a in profile.allergies.select_related("substance").all()
    ]
    conditions = [
        {
            "condition_id": str(c.condition_id),
            "condition_key": c.condition.key,
            "condition_label": c.condition.label,
        }
        for c in profile.conditions.select_related("condition").all()
    ]

    return {
        "age_group": profile.age_group,
        "pregnant": profile.pregnant,
        "breastfeeding": profile.breastfeeding,
        "allergies": allergies,
        "conditions": conditions,
    }


def _session_snapshot(session: SymptomSession) -> dict:
    return {
        "id": str(session.id),
        "severity": session.severity,
        "duration_hours": session.duration_hours,
        "measurements": session.measurements,
        "extracted": session.extracted,
        "triage_level": session.triage_level,
    }


class RecommendationGenerateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        ser = RecommendationGenerateSerializer(data=request.data)
        ser.is_valid(raise_exception=True)

        session_id = ser.validated_data["session_id"]

        try:
            session = SymptomSession.objects.get(
                id=session_id,
                user=request.user,
                deleted_at__isnull=True,
            )
        except SymptomSession.DoesNotExist:
            return Response({"detail": "Session not found."}, status=status.HTTP_404_NOT_FOUND)

        profile, _ = UserProfile.objects.get_or_create(user=request.user)

        inventory = (
            UserMedicationItem.objects
            .filter(user=request.user, deleted_at__isnull=True)
            .prefetch_related("substances", "categories")
            .all()
        )

        # Run engine
        results = generate_recommendations(
            session=session,
            profile=profile,
            inventory=list(inventory),
        )

        # Persist
        run = persist_run(
            user=request.user,
            session=session,
            profile_snapshot=_profile_snapshot(profile),
            session_snapshot=_session_snapshot(session),
            results=results,
        )

        # Build response from persisted items for consistency
        persisted = (
            RecommendationItem.objects
            .filter(run=run, is_blocked=False)
            .select_related("item")
            .order_by("-score", "item__custom_name")
        )

        response_items = []
        for p in persisted:
            response_items.append(
                {
                    "item_id": str(p.item_id),
                    "custom_name": p.item.custom_name,
                    "score": p.score,
                    "reasons": p.reasons,
                    "warnings": p.warnings,
                }
            )

        return Response(
            {
                "run_id": str(run.id),
                "session_id": str(session.id),
                "triage_level": run.triage_level,
                "engine_version": run.engine_version,
                "items": response_items,
            },
            status=status.HTTP_201_CREATED,
        )
