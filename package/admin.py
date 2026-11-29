from django.contrib import admin
from .models import Package


@admin.register(Package)
class PackageAdmin(admin.ModelAdmin):
    """Django Admin configuration for managing travel Package records."""

    list_display = (
        "package_id",
        "package_name",
        "price_per_person",
        "location",
        "state",
        "duration_starting",
        "duration_ending",
        "status",
    )
    list_filter = ("status", "state", "duration_starting")
    search_fields = ("package_id", "package_name", "location", "state", "theme")
