from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User
@admin.register(User)
class PortalUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Portal", {"fields": ("role", "phone", "district")}),)
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Portal", {"fields": ("email", "role", "phone", "district")}),
    )
    list_display = ("username", "email", "role", "district", "is_active")
    list_filter = ("role", "district")