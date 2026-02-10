from django.conf import settings
from django.db import models
from apps.common.models import BaseModel
from apps.catalog.models import Category, Substance


class MedicationForm(models.IntegerChoices):
    UNKNOWN = 0, "Unknown"
    TABLET = 1, "Tablet"
    CAPSULE = 2, "Capsule"
    SYRUP = 3, "Syrup"
    DROPS = 4, "Drops"
    SPRAY = 5, "Spray"
    CREAM = 6, "Cream"
    OINTMENT = 7, "Ointment"
    GEL = 8, "Gel"
    INHALER = 9, "Inhaler"
    SUPPOSITORY = 10, "Suppository"
    INJECTION = 11, "Injection"


class UserMedicationItem(BaseModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="medication_items",
    )

    # Optional "brand or display name" the user sees
    custom_name = models.CharField(max_length=256)

    form = models.PositiveSmallIntegerField(
        choices=MedicationForm.choices,
        default=MedicationForm.UNKNOWN,
    )

    # Strength (optional): 500 mg, 100 mg/ml, etc.
    strength_value = models.DecimalField(max_digits=10, decimal_places=3, null=True, blank=True)
    strength_unit = models.CharField(max_length=32, null=True, blank=True)

    # Quantity (optional): 20 tablets, 120 ml, etc.
    quantity = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    quantity_unit = models.CharField(max_length=32, null=True, blank=True)

    expires_at = models.DateField(null=True, blank=True)

    notes = models.TextField(blank=True, default="")
    safety_notes = models.TextField(blank=True, default="")

    is_active = models.BooleanField(default=True)

    substances = models.ManyToManyField(
        Substance,
        through="UserMedicationItemSubstance",
        related_name="user_items",
        blank=True,
    )

    categories = models.ManyToManyField(
        Category,
        through="UserMedicationItemCategory",
        related_name="user_items",
        blank=True,
    )

    class Meta:
        ordering = ["custom_name"]
        indexes = [
            models.Index(fields=["user", "is_active"]),
            models.Index(fields=["user", "expires_at"]),
        ]

    def __str__(self) -> str:
        return self.custom_name


class UserMedicationItemSubstance(BaseModel):
    item = models.ForeignKey(
        UserMedicationItem,
        on_delete=models.CASCADE,
        related_name="item_substances",
    )
    substance = models.ForeignKey(
        Substance,
        on_delete=models.CASCADE,
        related_name="substance_items",
    )

    # Optional per-item ingredient amount (if user knows it)
    amount = models.DecimalField(max_digits=10, decimal_places=3, null=True, blank=True)
    unit = models.CharField(max_length=32, null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["item", "substance"], name="uniq_item_substance")
        ]

    def __str__(self) -> str:
        return f"{self.item} -> {self.substance}"


class UserMedicationItemCategory(BaseModel):
    item = models.ForeignKey(
        UserMedicationItem,
        on_delete=models.CASCADE,
        related_name="item_categories",
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name="category_items",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["item", "category"], name="uniq_item_category")
        ]

    def __str__(self) -> str:
        return f"{self.item} -> {self.category}"
