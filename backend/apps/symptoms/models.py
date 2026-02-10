from django.conf import settings
from django.db import models
from apps.common.models import BaseModel


class TriageLevel(models.IntegerChoices):
    NONE = 0, "None"
    LOW = 1, "Low"
    MEDIUM = 2, "Medium"
    HIGH = 3, "High"


class SymptomSession(BaseModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="symptom_sessions",
    )

    input_text = models.TextField(help_text="Raw user input")
    severity = models.PositiveSmallIntegerField(default=1, help_text="1-5 user reported severity")
    duration_hours = models.IntegerField(null=True, blank=True)

    # Optional numeric readings: {"temperature_c": 38.2, "spo2_percent": 98}
    measurements = models.JSONField(default=dict, blank=True)

    # Structured output (SymptomFrame-like), produced by fallback parser or LLM later
    extracted = models.JSONField(default=dict, blank=True)

    triage_level = models.PositiveSmallIntegerField(
        choices=TriageLevel.choices,
        default=TriageLevel.NONE,
    )

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "created_at"]),
            models.Index(fields=["user", "triage_level"]),
        ]

    def __str__(self) -> str:
        return f"Session<{self.id}> user={self.user_id} triage={self.triage_level}"
