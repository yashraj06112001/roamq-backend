from django.urls import path
from .views import (
    BookingDetailAPIView,
    BookingListCreateAPIView,
    BookingStatusUpdateAPIView,
)

app_name = "bookings"

urlpatterns = [
    path("", BookingListCreateAPIView.as_view(), name="booking-list-create"),
    path("<int:booking_id>/", BookingDetailAPIView.as_view(), name="booking-detail"),
    path(
        "<int:booking_id>/status/",
        BookingStatusUpdateAPIView.as_view(),
        name="booking-status-update",
    ),
]
