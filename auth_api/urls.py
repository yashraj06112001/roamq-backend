from django.urls import path
from .views import (
    LoginAPIView,
    LogoutAPIView,
    MeAPIView,
    RegisterAPIView,
    TokenRefreshAPIView,
)

app_name = "auth_api"

urlpatterns = [
    # Public endpoints - no JWT required
    path("register/", RegisterAPIView.as_view(), name="auth-register"),
    path("login/",    LoginAPIView.as_view(),    name="auth-login"),
    path("refresh/",  TokenRefreshAPIView.as_view(), name="auth-token-refresh"),

    # Protected endpoints - valid access token required
    path("logout/",   LogoutAPIView.as_view(),   name="auth-logout"),
    path("me/",       MeAPIView.as_view(),        name="auth-me"),
]
