from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import User, UserSession


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    fieldsets = DjangoUserAdmin.fieldsets + (
        ("Jawabu Portal Fields", {"fields": ("phone", "role", "user_code", "failed_attempts", "locked_until")}),
    )
    list_display = ("username", "email", "role", "is_staff", "is_active")
    search_fields = ("username", "email")


@admin.register(UserSession)
class UserSessionAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "login_time", "last_activity", "expires_at", "revoked")
    list_filter = ("revoked", "login_time")
    search_fields = ("user__username", "user__email", "client_ip")

