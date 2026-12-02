from rest_framework import serializers
from .dtos import CreateUserDTO, UpdateUserDTO
from .models import CustomUser


class UserResponseSerializer(serializers.ModelSerializer):
    """Read-only serializer for exposing safe user fields."""

    class Meta:
        model = CustomUser
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "phone_number",
            "city",
            "country",
            "first_line_address",
            "second_line_address",
            "gender",
            "credits",
            "date_joined",
        ]
        read_only_fields = fields


class UserCreateSerializer(serializers.Serializer):
    """Validates incoming user registration payloads and converts to CreateUserDTO."""

    password = serializers.CharField(write_only=True, min_length=8)
    email = serializers.EmailField(required=False, allow_blank=True, allow_null=True)
    first_name = serializers.CharField(max_length=150 )
    last_name = serializers.CharField(max_length=150)
    phone_number = serializers.RegexField(
        regex=r"^\d{10}$",
        error_messages={"invalid": "Phone number must be exactly 10 digits."},
    )
    aadhar_number = serializers.CharField(
        max_length=12, required=False, allow_null=True, allow_blank=False
    )
    passport_number = serializers.CharField(
        max_length=20, required=False, allow_null=True, allow_blank=False
    )
    city = serializers.CharField(max_length=100, required=False, allow_null=True)
    country = serializers.CharField(max_length=100, required=False, allow_null=True)
    first_line_address = serializers.CharField(
        max_length=255, required=False, allow_null=True
    )
    second_line_address = serializers.CharField(
        max_length=255, required=False, allow_null=True
    )
    gender = serializers.ChoiceField(
        choices=CustomUser.GENDER_CHOICES, 
    )

    def to_dto(self) -> CreateUserDTO:
        first = self.validated_data["first_name"].strip().lower()
        last = self.validated_data["last_name"].strip().lower()
        phone = self.validated_data["phone_number"].strip()
        generated_username = f"{first}{last}{phone}".replace(" ", "")[:150]
        return CreateUserDTO(username=generated_username,**self.validated_data)


class UserUpdateSerializer(serializers.Serializer):
    """Validates partial user profile updates and converts to UpdateUserDTO."""

    email = serializers.EmailField(required=False, allow_blank=True, allow_null=True)
    first_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    last_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    phone_number = serializers.RegexField(
        regex=r"^\d{10}$",
        required=False,
        allow_null=True,
        error_messages={"invalid": "Phone number must be exactly 10 digits."},
    )
    aadhar_number = serializers.CharField(
        max_length=12, required=False, allow_null=True, allow_blank=False
    )
    passport_number = serializers.CharField(
        max_length=20, required=False, allow_null=True, allow_blank=False
    )
    city = serializers.CharField(max_length=100, required=False, allow_null=True)
    country = serializers.CharField(max_length=100, required=False, allow_null=True)
    first_line_address = serializers.CharField(
        max_length=255, required=False, allow_null=True
    )
    second_line_address = serializers.CharField(
        max_length=255, required=False, allow_null=True
    )
    gender = serializers.ChoiceField(
        choices=CustomUser.GENDER_CHOICES, required=False, allow_null=True
    )

    def to_dto(self) -> UpdateUserDTO:
        return UpdateUserDTO(**self.validated_data)


class AddCreditsSerializer(serializers.Serializer):
    """Validates credit top-up requests."""

    amount = serializers.IntegerField(min_value=1)
