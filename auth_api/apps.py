from django.apps import AppConfig


class AuthApiConfig(AppConfig):
    """
    Configuration class for the auth_api application.
    This app owns all JWT authentication endpoints:
      - POST /api/auth/register/   -> create account + return tokens
      - POST /api/auth/login/      -> validate credentials + return tokens
      - POST /api/auth/refresh/    -> exchange refresh token for new access token
      - POST /api/auth/logout/     -> blacklist the refresh token
      - GET  /api/auth/me/         -> return the currently authenticated user's profile
    """
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.auth_api"
