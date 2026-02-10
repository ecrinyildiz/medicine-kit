from django.contrib import admin
from .models import RecommendationRun, RecommendationItem


class RecommendationItemInline(admin.TabularInline):
    model = RecommendationItem
    extra = 0
    readonly_fields = ("item", "score", "is_blocked")


@admin.register(RecommendationRun)
class RecommendationRunAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "triage_level", "engine_version", "created_at")
    readonly_fields = ("session_snapshot", "profile_snapshot")
    inlines = [RecommendationItemInline]
