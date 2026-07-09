from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from accounts.models import User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    ordering = ("email",)
    list_display = ("email", "is_staff", "is_active", "created_at")
    fieldsets = DjangoUserAdmin.fieldsets + (
        ("Preferences", {"fields": ("timezone",)}),
    )
