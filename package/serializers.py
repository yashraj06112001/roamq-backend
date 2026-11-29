from rest_framework import serializers
from .dtos import CreatePackageDTO, UpdatePackageDTO
from .models import Package


class PackageResponseSerializer(serializers.ModelSerializer):
    """Read-only serializer for exposing Package details."""

    class Meta:
        model = Package
        fields = [
            "package_id",
            "package_name",
            "caption",
            "price_per_person",
            "location",
            "state",
            "short_description",
            "theme",
            "duration_starting",
            "duration_ending",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class PackageCreateSerializer(serializers.Serializer):
    """Validates incoming package creation payloads and converts them to CreatePackageDTO."""

    package_id = serializers.CharField(max_length=100)
    package_name = serializers.CharField(max_length=255)
    caption = serializers.CharField(max_length=255)
    price_per_person = serializers.IntegerField(min_value=0)
    location = serializers.CharField(max_length=255)
    state = serializers.CharField(max_length=100)
    short_description = serializers.CharField()
    theme = serializers.CharField(max_length=255)
    duration_starting = serializers.DateTimeField()
    duration_ending = serializers.DateTimeField()
    status = serializers.ChoiceField(
        choices=Package.STATUS_CHOICES,
        default=Package.STATUS_ACTIVE,
    )

    def validate(self, attrs: dict) -> dict:
        if attrs["duration_ending"] <= attrs["duration_starting"]:
            raise serializers.ValidationError(
                {
                    "duration_ending": (
                        "duration_ending must be strictly after duration_starting."
                    )
                }
            )
        return attrs

    def to_dto(self) -> CreatePackageDTO:
        return CreatePackageDTO(**self.validated_data)


class PackageUpdateSerializer(serializers.Serializer):
    """Validates partial package update payloads and converts them to UpdatePackageDTO."""

    package_name = serializers.CharField(max_length=255, required=False)
    caption = serializers.CharField(max_length=255, required=False)
    price_per_person = serializers.IntegerField(min_value=0, required=False)
    location = serializers.CharField(max_length=255, required=False)
    state = serializers.CharField(max_length=100, required=False)
    short_description = serializers.CharField(required=False)
    theme = serializers.CharField(max_length=255, required=False)
    duration_starting = serializers.DateTimeField(required=False)
    duration_ending = serializers.DateTimeField(required=False)
    status = serializers.ChoiceField(choices=Package.STATUS_CHOICES, required=False)

    def validate(self, attrs: dict) -> dict:
        start = attrs.get("duration_starting")
        end = attrs.get("duration_ending")
        if start and end and end <= start:
            raise serializers.ValidationError(
                {
                    "duration_ending": (
                        "duration_ending must be strictly after duration_starting."
                    )
                }
            )
        return attrs

    def to_dto(self) -> UpdatePackageDTO:
        return UpdatePackageDTO(**self.validated_data)


class PackageStatusUpdateSerializer(serializers.Serializer):
    """Validates package status updates ('active', 'inactive', 'going to happen', 'completed')."""

    status = serializers.ChoiceField(choices=Package.STATUS_CHOICES)
