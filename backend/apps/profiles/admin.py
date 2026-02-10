from django.contrib import admin
from .models import UserProfile, UserAllergy, UserCondition


class UserAllergyInline(admin.TabularInline):
    model = UserAllergy
    extra = 1


class UserConditionInline(admin.TabularInline):
    model = UserCondition
    extra = 1


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "age_group", "pregnant", "breastfeeding", "created_at")
    search_fields = ("user__email", "user__username")
    inlines = [UserAllergyInline, UserConditionInline]
