from django.conf import settings
from django.db import models
from apps.common.models import BaseModel
from apps.catalog.models import Substance
from apps.catalog.models import Condition


class AgeGroup(models.IntegerChoices):
    UNKNOWN = 0, "Unknown"
    AGE_0_2 = 1, "0-2"
    AGE_2_12 = 2, "2-12"
    AGE_12_18 = 3, "12-18"
    AGE_18_PLUS = 4, "18+"


class UserProfile(BaseModel):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    age_group = models.PositiveSmallIntegerField(choices=AgeGroup.choices, default=AgeGroup.UNKNOWN)
    pregnant = models.BooleanField(null=True, blank=True)
    breastfeeding = models.BooleanField(null=True, blank=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self) -> str:
        return f"Profile<{self.user_id}>"


class UserAllergy(BaseModel):
    profile = models.ForeignKey(
        UserProfile,
        on_delete=models.CASCADE,
        related_name="allergies",
    )
    substance = models.ForeignKey(
        Substance,
        on_delete=models.CASCADE,
        related_name="allergy_links",
    )
    severity = models.PositiveSmallIntegerField(null=True, blank=True)  # 1 mild, 2 moderate, 3 severe

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["profile", "substance"], name="uniq_profile_substance_allergy")
        ]

    def __str__(self) -> str:
        return f"{self.profile_id} allergic to {self.substance.name}"

class UserCondition(BaseModel):
    profile = models.ForeignKey(
        UserProfile,
        on_delete=models.CASCADE,
        related_name="conditions",
    )
    condition = models.ForeignKey(
        Condition,
        on_delete=models.CASCADE,
        related_name="profile_links",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["profile", "condition"], name="uniq_profile_condition")
        ]

    def __str__(self) -> str:
        return f"{self.profile_id} has {self.condition.key}"