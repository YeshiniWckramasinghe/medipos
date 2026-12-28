from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Pharmacy role", {"fields": ("role",)}),)
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Pharmacy role", {"fields": ("email", "role")}),
    )
    list_display = ("username", "email", "role", "is_active")
    list_filter = ("role", "is_active")