from django.contrib import admin
from .models import Category, Substance, Condition


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("key", "label", "parent", "created_at")
    search_fields = ("key", "label")
    list_filter = ("parent",)
    ordering = ("key",)


@admin.register(Substance)
class SubstanceAdmin(admin.ModelAdmin):
    list_display = ("name", "created_at")
    search_fields = ("name",)
    ordering = ("name",)


@admin.register(Condition)
class ConditionAdmin(admin.ModelAdmin):
    list_display = ("key", "label", "created_at")
    search_fields = ("key", "label")
    ordering = ("key",)
