from rest_framework import serializers
from .models import SymptomSession


class SymptomSessionCreateSerializer(serializers.Serializer):
    input_text = serializers.CharField()
    severity = serializers.IntegerField(min_value=1, max_value=5, required=False, default=1)
    duration_hours = serializers.IntegerField(min_value=0, required=False, allow_null=True)
    measurements = serializers.DictField(required=False, default=dict)


class SymptomSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = SymptomSession
        fields = [
            "id",
            "input_text",
            "severity",
            "duration_hours",
            "measurements",
            "extracted",
            "triage_level",
            "created_at",
            "updated_at",
        ]
