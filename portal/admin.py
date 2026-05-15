from django.contrib import admin

from .models import AuditLog, BitrixIdentity, EmployeeSettings, Portal, ReviewSettings, Service


@admin.register(Portal)
class PortalAdmin(admin.ModelAdmin):
    list_display = ("domain", "member_id", "last_seen_at", "created_at")
    search_fields = ("domain", "member_id")


@admin.register(BitrixIdentity)
class BitrixIdentityAdmin(admin.ModelAdmin):
    list_display = (
        "display_name",
        "portal",
        "bitrix_user_id",
        "email",
        "last_seen_at",
    )
    list_filter = ("portal",)
    search_fields = (
        "first_name",
        "last_name",
        "email",
        "bitrix_login",
        "bitrix_user_id",
        "portal__domain",
        "portal__member_id",
    )


@admin.register(EmployeeSettings)
class EmployeeSettingsAdmin(admin.ModelAdmin):
    list_display = ("identity", "test_checkbox", "display_name", "updated_at")
    search_fields = ("identity__first_name", "identity__last_name", "display_name")


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "is_active", "sort_order", "updated_at")
    list_filter = ("is_active",)
    search_fields = ("code", "name", "description")
    ordering = ("sort_order", "name")


@admin.register(ReviewSettings)
class ReviewSettingsAdmin(admin.ModelAdmin):
    list_display = ("identity", "enabled", "updated_at")
    list_filter = ("enabled", "identity__portal")
    search_fields = (
        "identity__first_name",
        "identity__last_name",
        "identity__email",
        "identity__bitrix_user_id",
    )


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("action", "actor", "target_identity", "created_at")
    list_filter = ("action", "created_at")
    search_fields = ("action", "actor__email", "target_identity__email")
    readonly_fields = ("actor", "target_identity", "action", "payload", "created_at")

    def has_add_permission(self, request):
        return False
