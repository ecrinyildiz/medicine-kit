from django.conf import settings
from django.db import models
from apps.common.models import BaseModel
from apps.inventory.models import UserMedicationItem
from apps.symptoms.models import SymptomSession


class RecommendationRun(BaseModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="recommendation_runs",
    )
    session = models.ForeignKey(
        SymptomSession,
        on_delete=models.CASCADE,
        related_name="recommendation_runs",
    )

    triage_level = models.PositiveSmallIntegerField()
    engine_version = models.CharField(max_length=32, default="v0")

    # Full structured snapshot for reproducibility
    session_snapshot = models.JSONField()
    profile_snapshot = models.JSONField()

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"RecommendationRun<{self.id}> user={self.user_id}"


class RecommendationItem(BaseModel):
    run = models.ForeignKey(
        RecommendationRun,
        on_delete=models.CASCADE,
        related_name="items",
    )
    item = models.ForeignKey(
        UserMedicationItem,
        on_delete=models.CASCADE,
        related_name="recommendation_items",
    )

    score = models.PositiveSmallIntegerField(help_text="0–100 deterministic score")

    reasons = models.JSONField(default=list)
    warnings = models.JSONField(default=list)

    is_blocked = models.BooleanField(default=False)
    block_reason = models.CharField(max_length=256, blank=True, default="")

    class Meta:
        ordering = ["-score"]
        constraints = [
            models.UniqueConstraint(fields=["run", "item"], name="uniq_run_item")
        ]

    def __str__(self) -> str:
        return f"{self.item.custom_name} ({self.score})"
