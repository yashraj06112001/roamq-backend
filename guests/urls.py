from django.urls import path
from .views import (
    GuestAttendenceUpdateAPIView,
    GuestDetailAPIView,
    GuestListCreateAPIView,
    GuestStatusUpdateAPIView,
)

app_name = "guests"

urlpatterns = [
    path("", GuestListCreateAPIView.as_view(), name="guest-list-create"),
    path("<int:guest_id>/", GuestDetailAPIView.as_view(), name="guest-detail"),
    path(
        "<int:guest_id>/status/",
        GuestStatusUpdateAPIView.as_view(),
        name="guest-status-update",
    ),
    path(
        "<int:guest_id>/attendence/",
        GuestAttendenceUpdateAPIView.as_view(),
        name="guest-attendence-update",
    ),
]
