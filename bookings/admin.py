from django.contrib import admin
from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "package",
        "status",
        "travel_date",
        "number_of_travelers",
        "total_price",
        "created_at",
    )
    list_filter = ("status", "travel_date", "created_at")
    search_fields = ("user__username", "user__email", "package")
