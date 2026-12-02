from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator


class CustomUser(AbstractUser):
    """
    Extended user model for roamQ.

    Role hierarchy (highest → lowest privilege):
        superadmin  – Full system access; can promote/demote any user role.
        admin       – Can manage users, packages, bookings, and guests.
        user        – Standard end-user; can view and manage own bookings/guests.

    The role field is stored directly on the user row so it is embedded
    into the JWT payload at login time, allowing stateless role-checks
    on every protected endpoint without an extra DB query.
    """

    # -----------------------------------------------------------------
    # Role constants – import these in permission classes instead of
    # using raw strings so a typo is caught by Python at import time.
    # -----------------------------------------------------------------
    ROLE_USER       = "user"
    ROLE_ADMIN      = "admin"
    ROLE_SUPERADMIN = "superadmin"

    ROLE_CHOICES = [
        (ROLE_USER,       "User"),
        (ROLE_ADMIN,      "Admin"),
        (ROLE_SUPERADMIN, "Super Admin"),
    ]

    # Validator shared across all phone-number fields
    phone_validator = RegexValidator(
        regex=r'^\d{10}$',
        message="Phone number must be exactly 10 digits.",
    )

    # Role of the user – defaults to the least-privileged role on registration
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default=ROLE_USER,
    )

    # Contact
    phone_number = models.CharField(
        max_length=10, unique=True, blank=True, null=True,
        validators=[phone_validator],
    )

    # Identity (sensitive – should be encrypted in production)
    aadhar_number  = models.CharField(max_length=12, unique=True, blank=True, null=True)
    passport_number = models.CharField(max_length=20, unique=True, blank=True, null=True)

    # Location
    city               = models.CharField(max_length=100, blank=True, null=True)
    country            = models.CharField(max_length=100, blank=True, null=True)
    first_line_address  = models.CharField(max_length=255, blank=True, null=True)
    second_line_address = models.CharField(max_length=255, blank=True, null=True)

    # Personal
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
        ('N', 'Prefer not to say'),
    ]
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True, null=True)

    # Business
    credits = models.PositiveIntegerField(default=0)

    # -----------------------------------------------------------------
    # Convenience role-check properties
    # Use these in services / permission classes to avoid string literals.
    # -----------------------------------------------------------------

    @property
    def is_superadmin(self) -> bool:
        """True when the user has the highest privilege level."""
        return self.role == self.ROLE_SUPERADMIN

    @property
    def is_admin(self) -> bool:
        """True when the user is an admin OR superadmin (superadmin inherits admin rights)."""
        return self.role in (self.ROLE_ADMIN, self.ROLE_SUPERADMIN)

    @property
    def is_regular_user(self) -> bool:
        """True when the user has standard (lowest) privilege level."""
        return self.role == self.ROLE_USER

    def __str__(self) -> str:
        return f"{self.username} ({self.role})"