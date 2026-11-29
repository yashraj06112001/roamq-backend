from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import models
from django.db.models import F, Q


class Package(models.Model):
    """Represents a travel package with schedule, pricing, location, and lifecycle status."""

    # Allowed lifecycle statuses for a travel package
    STATUS_ACTIVE = "active"
    STATUS_INACTIVE = "inactive"
    STATUS_GOING_TO_HAPPEN = "going to happen"
    STATUS_COMPLETED = "completed"

    STATUS_CHOICES = [
        (STATUS_ACTIVE, "Active"),
        (STATUS_INACTIVE, "Inactive"),
        (STATUS_GOING_TO_HAPPEN, "Going to happen"),
        (STATUS_COMPLETED, "Completed"),
    ]

    # Varchar primary key uniquely identifying each package (e.g. "PKG-HIM-001")
    package_id = models.CharField(max_length=100, primary_key=True)

    # Display name and marketing caption of the package
    package_name = models.CharField(max_length=255)
    caption = models.CharField(max_length=255)

    # Integer price per person
    price_per_person = models.PositiveIntegerField()

    # Geographic details (city/locality and state)
    location = models.CharField(max_length=255)
    state = models.CharField(max_length=100)

    # Unlimited-length description filled via a textarea in the frontend
    short_description = models.TextField()

    # One-line theme summary of the package
    theme = models.CharField(max_length=255)

    # Start and end date/time of the package trip
    duration_starting = models.DateTimeField()
    duration_ending = models.DateTimeField()

    # Current lifecycle status of the package
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_ACTIVE,
    )

    # Audit timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            # Database-level check ensuring end datetime is strictly after start datetime
            models.CheckConstraint(
                condition=Q(duration_ending__gt=F("duration_starting")),
                name="package_duration_ending_after_starting",
            ),
        ]

    def clean(self) -> None:
        """Validate model-level invariants before saving via forms or admin."""
        super().clean()

        if self.package_id:
            self.package_id = self.package_id.strip()

        if not self.package_id:
            raise DjangoValidationError("package_id cannot be blank.")

        if (
            self.duration_starting
            and self.duration_ending
            and self.duration_ending <= self.duration_starting
        ):
            raise DjangoValidationError(
                "duration_ending must be strictly after duration_starting."
            )

    def __str__(self) -> str:
        return f"{self.package_id} - {self.package_name} ({self.status})"
