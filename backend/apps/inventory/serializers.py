from rest_framework import serializers
from apps.catalog.models import Substance, Category
from .models import UserMedicationItem, MedicationForm


class UserMedicationItemReadSerializer(serializers.ModelSerializer):
    form_display = serializers.CharField(source="get_form_display", read_only=True)
    substances = serializers.SerializerMethodField()
    categories = serializers.SerializerMethodField()

    class Meta:
        model = UserMedicationItem
        fields = [
            "id",
            "custom_name",
            "form",
            "form_display",
            "strength_value",
            "strength_unit",
            "quantity",
            "quantity_unit",
            "expires_at",
            "notes",
            "safety_notes",
            "is_active",
            "substances",
            "categories",
            "created_at",
            "updated_at",
        ]

    def get_substances(self, obj):
        qs = obj.substances.all().order_by("name")
        return [{"id": str(s.id), "name": s.name} for s in qs]

    def get_categories(self, obj):
        qs = obj.categories.all().order_by("key")
        return [{"id": str(c.id), "key": c.key, "label": c.label} for c in qs]


class UserMedicationItemWriteSerializer(serializers.ModelSerializer):
    substance_ids = serializers.ListField(
        child=serializers.UUIDField(),
        required=False,
        allow_empty=True,
        write_only=True,
        help_text="List of Substance UUIDs",
    )
    category_ids = serializers.ListField(
        child=serializers.UUIDField(),
        required=False,
        allow_empty=True,
        write_only=True,
        help_text="List of Category UUIDs",
    )

    class Meta:
        model = UserMedicationItem
        fields = [
            "id",
            "custom_name",
            "form",
            "strength_value",
            "strength_unit",
            "quantity",
            "quantity_unit",
            "expires_at",
            "notes",
            "safety_notes",
            "is_active",
            "substance_ids",
            "category_ids",
        ]

    def validate(self, attrs):
        # Strength consistency
        strength_value = attrs.get("strength_value", None)
        strength_unit = attrs.get("strength_unit", None)

        if strength_value is not None and not strength_unit:
            raise serializers.ValidationError({"strength_unit": "strength_unit is required when strength_value is set."})

        # Quantity consistency
        quantity = attrs.get("quantity", None)
        quantity_unit = attrs.get("quantity_unit", None)

        if quantity is not None and not quantity_unit:
            raise serializers.ValidationError({"quantity_unit": "quantity_unit is required when quantity is set."})

        return attrs

    def _set_m2m(self, item: UserMedicationItem, substance_ids, category_ids):
        if substance_ids is not None:
            substances = Substance.objects.filter(id__in=substance_ids)
            found_ids = set(str(s.id) for s in substances)
            missing = [str(x) for x in substance_ids if str(x) not in found_ids]
            if missing:
                raise serializers.ValidationError({"substance_ids": f"Unknown substance ids: {missing}"})
            item.substances.set(substances)

        if category_ids is not None:
            categories = Category.objects.filter(id__in=category_ids)
            found_ids = set(str(c.id) for c in categories)
            missing = [str(x) for x in category_ids if str(x) not in found_ids]
            if missing:
                raise serializers.ValidationError({"category_ids": f"Unknown category ids: {missing}"})
            item.categories.set(categories)

    def create(self, validated_data):
        substance_ids = validated_data.pop("substance_ids", None)
        category_ids = validated_data.pop("category_ids", None)

        request = self.context["request"]
        item = UserMedicationItem.objects.create(user=request.user, **validated_data)

        self._set_m2m(item, substance_ids, category_ids)
        return item

    def update(self, instance, validated_data):
        substance_ids = validated_data.pop("substance_ids", None)
        category_ids = validated_data.pop("category_ids", None)

        for k, v in validated_data.items():
            setattr(instance, k, v)
        instance.save()

        self._set_m2m(instance, substance_ids, category_ids)
        return instance
