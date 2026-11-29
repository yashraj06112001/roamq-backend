from django.urls import path
from .views import (
    PackageDetailAPIView,
    PackageListCreateAPIView,
    PackageStatusUpdateAPIView,
)

app_name = "package"

urlpatterns = [
    path("", PackageListCreateAPIView.as_view(), name="package-list-create"),
    path("<str:package_id>/", PackageDetailAPIView.as_view(), name="package-detail"),
    path(
        "<str:package_id>/status/",
        PackageStatusUpdateAPIView.as_view(),
        name="package-status-update",
    ),
]
