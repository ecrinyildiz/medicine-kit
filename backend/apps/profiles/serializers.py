from rest_framework import serializers
from apps.catalog.models import Substance, Condition
from .models import UserProfile, UserAllergy, UserCondition


class UserAllergySerializer(serializers.ModelSerializer):
    substance = serializers.SerializerMethodField()

    class Meta:
        model = UserAllergy
        fields = ["id", "substance", "severity", "created_at"]

    def get_substance(self, obj):
        return {"id": str(obj.substance_id), "name": obj.substance.name}


class UserConditionSerializer(serializers.ModelSerializer):
    condition = serializers.SerializerMethodField()

    class Meta:
        model = UserCondition
        fields = ["id", "condition", "created_at"]

    def get_condition(self, obj):
        return {"id": str(obj.condition_id), "key": obj.condition.key, "label": obj.condition.label}


class UserProfileSerializer(serializers.ModelSerializer):
    age_group_display = serializers.CharField(source="get_age_group_display", read_only=True)
    allergies = UserAllergySerializer(many=True, read_only=True)
    conditions = UserConditionSerializer(many=True, read_only=True)

    class Meta:
        model = UserProfile
        fields = [
            "id",
            "age_group",
            "age_group_display",
            "pregnant",
            "breastfeeding",
            "allergies",
            "conditions",
            "created_at",
            "updated_at",
        ]


class CreateAllergySerializer(serializers.Serializer):
    substance_id = serializers.UUIDField()
    severity = serializers.IntegerField(required=False, min_value=1, max_value=3, allow_null=True)

    def validate_substance_id(self, value):
        if not Substance.objects.filter(id=value).exists():
            raise serializers.ValidationError("Unknown substance_id.")
        return value


class CreateConditionSerializer(serializers.Serializer):
    condition_id = serializers.UUIDField()

    def validate_condition_id(self, value):
        if not Condition.objects.filter(id=value).exists():
            raise serializers.ValidationError("Unknown condition_id.")
        return value
