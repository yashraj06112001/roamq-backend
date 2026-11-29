from django.apps import AppConfig


class PackageConfig(AppConfig):
    """Configuration class for the package application."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.package"
