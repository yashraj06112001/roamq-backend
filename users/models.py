from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
# Create your models here.
class CustomUser(AbstractUser):
    phone_validator = RegexValidator(
    regex=r'^\d{10}$',
    message="Phone number must be exactly 10 digits."
)

    # Contact
    phone_number = models.CharField(max_length=10, unique=True, blank=True, null=True,validators=[phone_validator])

    # Identity (sensitive — production mein encrypt karna chahiye)
    aadhar_number = models.CharField(max_length=12,unique=True, blank=True, null=True)
    passport_number = models.CharField(max_length=20,unique=True, blank=True, null=True)

    # Location
    city = models.CharField(max_length=100, blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    first_line_address = models.CharField(max_length=255, blank=True, null=True)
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

    def __str__(self):
        return self.username