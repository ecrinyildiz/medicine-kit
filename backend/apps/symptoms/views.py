from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import SymptomSession
from .serializers import SymptomSessionCreateSerializer, SymptomSessionSerializer
from .services.triage import compute_triage
from .services.fallback_parser import parse_to_symptom_frame


class SymptomSessionCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        ser = SymptomSessionCreateSerializer(data=request.data)
        ser.is_valid(raise_exception=True)

        input_text = ser.validated_data["input_text"]
        severity = ser.validated_data.get("severity", 1)
        duration_hours = ser.validated_data.get("duration_hours", None)
        measurements = ser.validated_data.get("measurements", {}) or {}

        triage_res = compute_triage(input_text=input_text, severity=severity, measurements=measurements)

        extracted = parse_to_symptom_frame(
            input_text=input_text,
            severity=severity,
            duration_hours=duration_hours,
            measurements=measurements,
        )
        # merge red flags from triage into extracted
        extracted["red_flags"] = triage_res["red_flags"]

        session = SymptomSession.objects.create(
            user=request.user,
            input_text=input_text,
            severity=severity,
            duration_hours=duration_hours,
            measurements=measurements,
            extracted=extracted,
            triage_level=triage_res["triage_level"],
        )

        return Response(SymptomSessionSerializer(session).data, status=status.HTTP_201_CREATED)


class SymptomSessionDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, session_id):
        try:
            session = SymptomSession.objects.get(id=session_id, user=request.user, deleted_at__isnull=True)
        except SymptomSession.DoesNotExist:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

        return Response(SymptomSessionSerializer(session).data)
