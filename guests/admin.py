from django.contrib import admin
from .models import Guest


@admin.register(Guest)
class GuestAdmin(admin.ModelAdmin):
    """Django Admin configuration for managing Guest records."""

    list_display = (
        "guest_id",
        "name",
        "team_lead",
        "package_id",
        "phone_number",
        "status",
        "attendence",
        "created_at",
    )
    list_filter = ("status", "attendence", "package_id", "created_at")
    search_fields = (
        "name",
        "phone_number",
        "aadharcard_number",
        "pancard_number",
        "package_id",
        "team_lead__username",
    )
