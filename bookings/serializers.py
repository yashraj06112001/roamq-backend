from decimal import Decimal
from rest_framework import serializers
from .dtos import CreateBookingDTO, UpdateBookingDTO
from .models import Booking


class BookingResponseSerializer(serializers.ModelSerializer):
    """Read-only serializer for exposing booking details with username."""

    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = Booking
        fields = [
            "id",
            "username",
            "package",
            "status",
            "travel_date",
            "number_of_travelers",
            "total_price",
            "notes",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class BookingCreateSerializer(serializers.Serializer):
    """Validates incoming booking creation payloads and converts to CreateBookingDTO."""

    username = serializers.CharField(max_length=150)
    package = serializers.CharField(max_length=255)
    travel_date = serializers.DateField(required=False, allow_null=True)
    number_of_travelers = serializers.IntegerField(min_value=1, default=1)
    total_price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal("0.00"),
        default=Decimal("0.00"),
    )
    notes = serializers.CharField(required=False, allow_blank=True, allow_null=True)

    def to_dto(self) -> CreateBookingDTO:
        return CreateBookingDTO(**self.validated_data)


class BookingUpdateSerializer(serializers.Serializer):
    """Validates partial booking updates and converts to UpdateBookingDTO."""

    package = serializers.CharField(max_length=255, required=False)
    travel_date = serializers.DateField(required=False, allow_null=True)
    number_of_travelers = serializers.IntegerField(min_value=1, required=False)
    total_price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal("0.00"),
        required=False,
    )
    notes = serializers.CharField(required=False, allow_blank=True, allow_null=True)

    def to_dto(self) -> UpdateBookingDTO:
        return UpdateBookingDTO(**self.validated_data)


class BookingStatusUpdateSerializer(serializers.Serializer):
    """Validates booking status transition payloads."""

    status = serializers.ChoiceField(choices=Booking.STATUS_CHOICES)
