from django.contrib import admin
from .models import (
    UserMedicationItem,
    UserMedicationItemSubstance,
    UserMedicationItemCategory,
)


class UserMedicationItemSubstanceInline(admin.TabularInline):
    model = UserMedicationItemSubstance
    extra = 1


class UserMedicationItemCategoryInline(admin.TabularInline):
    model = UserMedicationItemCategory
    extra = 1


@admin.register(UserMedicationItem)
class UserMedicationItemAdmin(admin.ModelAdmin):
    list_display = ("custom_name", "user", "form", "expires_at", "is_active", "created_at")
    search_fields = ("custom_name", "user__email")
    list_filter = ("form", "is_active")
    inlines = [UserMedicationItemSubstanceInline, UserMedicationItemCategoryInline]
