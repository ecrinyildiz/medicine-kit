from django.db import models
from apps.common.models import BaseModel


class Category(BaseModel):
    key = models.CharField(
        max_length=64,
        unique=True,
        help_text="Stable identifier, e.g. PAIN_FEVER, COLD_FLU"
    )
    label = models.CharField(
        max_length=128,
        help_text="Human-readable label"
    )
    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="children"
    )

    class Meta:
        ordering = ["key"]
        verbose_name_plural = "Categories"

    def __str__(self) -> str:
        return f"{self.key} ({self.label})"


class Substance(BaseModel):
    name = models.CharField(
        max_length=128,
        unique=True,
        help_text="Active ingredient name (e.g. Paracetamol)"
    )

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name

class Condition(BaseModel):
    key = models.CharField(max_length=64, unique=True, help_text="Stable identifier, e.g. ASTHMA, HYPERTENSION")
    label = models.CharField(max_length=128)

    class Meta:
        ordering = ["key"]

    def __str__(self) -> str:
        return f"{self.key} ({self.label})"

