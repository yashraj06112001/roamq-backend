from rest_framework import serializers
from .dtos import CreateGuestDTO, UpdateGuestDTO
from .models import Guest


class GuestResponseSerializer(serializers.ModelSerializer):
    """Read-only serializer for exposing Guest details and team lead info."""

    team_lead_id = serializers.IntegerField(source="team_lead.id", read_only=True)
    team_lead_username = serializers.CharField(
        source="team_lead.username", read_only=True
    )

    class Meta:
        model = Guest
        fields = [
            "guest_id",
            "name",
            "aadharcard_number",
            "pancard_number",
            "team_lead_id",
            "team_lead_username",
            "package_id",
            "phone_number",
            "alternate_phone_number",
            "status",
            "attendence",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class _BaseGuestInputSerializer(serializers.Serializer):
    """Shared normalization and cross-field validation for Guest input serializers."""

    @staticmethod
    def _normalize_optional_str(value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        return stripped if stripped else None

    def validate_aadharcard_number(self, value: str | None) -> str | None:
        return self._normalize_optional_str(value)

    def validate_pancard_number(self, value: str | None) -> str | None:
        normalized = self._normalize_optional_str(value)
        # Normalize PAN card characters to uppercase before regex validation/storage
        return normalized.upper() if normalized else None

    def validate_alternate_phone_number(self, value: str | None) -> str | None:
        return self._normalize_optional_str(value)


class GuestCreateSerializer(_BaseGuestInputSerializer):
    """Validates incoming guest creation payloads and converts them to CreateGuestDTO."""

    name = serializers.CharField(max_length=255)
    aadharcard_number = serializers.RegexField(
        regex=r"^\d{12}$",
        required=False,
        allow_null=True,
        allow_blank=True,
        error_messages={"invalid": "Aadhar card number must be exactly 12 digits."},
    )
    pancard_number = serializers.RegexField(
        regex=r"^[A-Za-z]{5}\d{4}[A-Za-z]$",
        required=False,
        allow_null=True,
        allow_blank=True,
        error_messages={
            "invalid": "PAN card number must be 10 characters (e.g., ABCDE1234F)."
        },
    )
    team_lead = serializers.IntegerField(min_value=1)
    package_id = serializers.CharField(max_length=100)
    phone_number = serializers.RegexField(
        regex=r"^\d{10}$",
        error_messages={"invalid": "Phone number must be exactly 10 digits."},
    )
    alternate_phone_number = serializers.RegexField(
        regex=r"^\d{10}$",
        required=False,
        allow_null=True,
        allow_blank=True,
        error_messages={
            "invalid": "Alternate phone number must be exactly 10 digits."
        },
    )
    status = serializers.ChoiceField(
        choices=Guest.STATUS_CHOICES,
        default=Guest.STATUS_ACTIVE,
    )
    attendence = serializers.BooleanField(default=False)

    def validate(self, attrs: dict) -> dict:
        aadhar = attrs.get("aadharcard_number")
        pan = attrs.get("pancard_number")
        if not aadhar and not pan:
            raise serializers.ValidationError(
                "At least one of aadharcard_number or pancard_number must be provided."
            )

        alt_phone = attrs.get("alternate_phone_number")
        if alt_phone and alt_phone == attrs.get("phone_number"):
            raise serializers.ValidationError(
                {
                    "alternate_phone_number": (
                        "Alternate phone number cannot be the same as phone_number."
                    )
                }
            )
        return attrs

    def to_dto(self) -> CreateGuestDTO:
        data = dict(self.validated_data)
        team_lead_id = data.pop("team_lead")
        return CreateGuestDTO(team_lead_id=team_lead_id, **data)


class GuestUpdateSerializer(_BaseGuestInputSerializer):
    """Validates partial guest updates and converts them to UpdateGuestDTO."""

    name = serializers.CharField(max_length=255, required=False)
    aadharcard_number = serializers.RegexField(
        regex=r"^\d{12}$",
        required=False,
        allow_null=True,
        allow_blank=True,
        error_messages={"invalid": "Aadhar card number must be exactly 12 digits."},
    )
    pancard_number = serializers.RegexField(
        regex=r"^[A-Za-z]{5}\d{4}[A-Za-z]$",
        required=False,
        allow_null=True,
        allow_blank=True,
        error_messages={
            "invalid": "PAN card number must be 10 characters (e.g., ABCDE1234F)."
        },
    )
    team_lead = serializers.IntegerField(min_value=1, required=False)
    package_id = serializers.CharField(max_length=100, required=False)
    phone_number = serializers.RegexField(
        regex=r"^\d{10}$",
        required=False,
        error_messages={"invalid": "Phone number must be exactly 10 digits."},
    )
    alternate_phone_number = serializers.RegexField(
        regex=r"^\d{10}$",
        required=False,
        allow_null=True,
        allow_blank=True,
        error_messages={
            "invalid": "Alternate phone number must be exactly 10 digits."
        },
    )
    status = serializers.ChoiceField(choices=Guest.STATUS_CHOICES, required=False)
    attendence = serializers.BooleanField(required=False)

    def validate(self, attrs: dict) -> dict:
        phone = attrs.get("phone_number")
        alt_phone = attrs.get("alternate_phone_number")
        if phone and alt_phone and phone == alt_phone:
            raise serializers.ValidationError(
                {
                    "alternate_phone_number": (
                        "Alternate phone number cannot be the same as phone_number."
                    )
                }
            )
        return attrs

    def to_dto(self) -> UpdateGuestDTO:
        data = dict(self.validated_data)
        team_lead_id = data.pop("team_lead", None)
        return UpdateGuestDTO(team_lead_id=team_lead_id, **data)


class GuestStatusUpdateSerializer(serializers.Serializer):
    """Validates guest status update payloads ('active' or 'deactive')."""

    status = serializers.ChoiceField(choices=Guest.STATUS_CHOICES)


class GuestAttendenceUpdateSerializer(serializers.Serializer):
    """Validates guest attendence update payloads (reached or not)."""

    attendence = serializers.BooleanField()
