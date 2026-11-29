from django.conf import settings
from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.validators import RegexValidator
from django.db import models
from django.db.models import F, Q


class Guest(models.Model):
    """Represents a travel guest associated with a team lead (CustomUser) and a package."""

    # Allowed status choices indicating whether the guest is coming or not
    STATUS_ACTIVE = "active"
    STATUS_DEACTIVE = "deactive"
    STATUS_CHOICES = [
        (STATUS_ACTIVE, "Active"),
        (STATUS_DEACTIVE, "Deactive"),
    ]

    # Reusable validators for phone numbers and Indian identity documents
    phone_validator = RegexValidator(
        regex=r"^\d{10}$",
        message="Phone number must be exactly 10 digits.",
    )
    aadhar_validator = RegexValidator(
        regex=r"^\d{12}$",
        message="Aadhar card number must be exactly 12 digits.",
    )
    pan_validator = RegexValidator(
        regex=r"^[A-Z]{5}\d{4}[A-Z]$",
        message="PAN card number must be 10 characters (e.g., ABCDE1234F).",
    )

    # Explicit primary key uniquely identifying each guest
    guest_id = models.BigAutoField(primary_key=True)

    # Guest full name
    name = models.CharField(max_length=255)

    # Identity documents: at least one of aadharcard_number or pancard_number is required
    aadharcard_number = models.CharField(
        max_length=12,
        blank=True,
        null=True,
        validators=[aadhar_validator],
    )
    pancard_number = models.CharField(
        max_length=10,
        blank=True,
        null=True,
        validators=[pan_validator],
    )

    # Foreign key referencing the team lead in the users table (stores user ID)
    team_lead = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="guests",
    )

    # Package identifier stored as a string until the packages table is introduced
    package_id = models.CharField(max_length=100)

    # Contact numbers (alternate_phone_number must differ from phone_number)
    phone_number = models.CharField(
        max_length=10,
        validators=[phone_validator],
    )
    alternate_phone_number = models.CharField(
        max_length=10,
        blank=True,
        null=True,
        validators=[phone_validator],
    )

    # Participation status ("active" = coming, "deactive" = not coming)
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default=STATUS_ACTIVE,
    )

    # Attendance flag indicating whether the guest has reached or not
    attendence = models.BooleanField(default=False)

    # Audit timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            # Database-level check ensuring at least one identity document is provided
            models.CheckConstraint(
                condition=(
                    (Q(aadharcard_number__isnull=False) & ~Q(aadharcard_number=""))
                    | (Q(pancard_number__isnull=False) & ~Q(pancard_number=""))
                ),
                name="guest_requires_aadhar_or_pan",
            ),
            # Database-level check ensuring alternate phone differs from primary phone
            models.CheckConstraint(
                condition=(
                    Q(alternate_phone_number__isnull=True)
                    | ~Q(alternate_phone_number=F("phone_number"))
                ),
                name="guest_alternate_phone_must_differ",
            ),
        ]

    def clean(self) -> None:
        """Validate model-level invariants before saving via forms or admin."""
        super().clean()

        # Normalize empty strings to None so null checks stay consistent
        if self.aadharcard_number == "":
            self.aadharcard_number = None
        if self.pancard_number == "":
            self.pancard_number = None
        if self.alternate_phone_number == "":
            self.alternate_phone_number = None

        if not self.aadharcard_number and not self.pancard_number:
            raise DjangoValidationError(
                "At least one of aadharcard_number or pancard_number must be provided."
            )

        if (
            self.alternate_phone_number
            and self.alternate_phone_number == self.phone_number
        ):
            raise DjangoValidationError(
                "alternate_phone_number cannot be the same as phone_number."
            )

    def __str__(self) -> str:
        return f"{self.guest_id} - {self.name} ({self.status})"
