from rest_framework import serializers


class RecommendationGenerateSerializer(serializers.Serializer):
    session_id = serializers.UUIDField()
