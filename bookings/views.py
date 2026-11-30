from typing import Optional
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.exceptions import DomainError
from apps.common.http import domain_error_to_response
from .dependencies import get_booking_service
from .interfaces import IBookingService
from .serializers import (
    BookingCreateSerializer,
    BookingResponseSerializer,
    BookingStatusUpdateSerializer,
    BookingUpdateSerializer,
)


class BaseBookingAPIView(APIView):
    """
    Base view supporting constructor dependency injection for IBookingService.
    All booking endpoints require a valid JWT access token.
    """
    permission_classes = [IsAuthenticated]

    booking_service: Optional[IBookingService] = None

    def __init__(self, booking_service: Optional[IBookingService] = None, **kwargs):
        super().__init__(**kwargs)
        self._booking_service = booking_service

    def get_service(self) -> IBookingService:
        return self._booking_service or self.booking_service or get_booking_service()


class BookingListCreateAPIView(BaseBookingAPIView):
    """List bookings (with optional username/status filters) or create a new booking."""

    def get(self, request: Request) -> Response:
        username = request.query_params.get("username")
        status_filter = request.query_params.get("status")
        try:
            bookings = self.get_service().list_bookings(
                username=username,
                status_filter=status_filter,
            )
        except DomainError as exc:
            return domain_error_to_response(exc)
        serializer = BookingResponseSerializer(bookings, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request: Request) -> Response:
        serializer = BookingCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            booking = self.get_service().create_booking(serializer.to_dto())
        except DomainError as exc:
            return domain_error_to_response(exc)
        return Response(
            BookingResponseSerializer(booking).data,
            status=status.HTTP_201_CREATED,
        )


class BookingDetailAPIView(BaseBookingAPIView):
    """Retrieve, update, or delete a specific booking."""

    def get(self, request: Request, booking_id: int) -> Response:
        try:
            booking = self.get_service().get_booking(booking_id)
        except DomainError as exc:
            return domain_error_to_response(exc)
        return Response(
            BookingResponseSerializer(booking).data,
            status=status.HTTP_200_OK,
        )

    def patch(self, request: Request, booking_id: int) -> Response:
        serializer = BookingUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        try:
            booking = self.get_service().update_booking(booking_id, serializer.to_dto())
        except DomainError as exc:
            return domain_error_to_response(exc)
        return Response(
            BookingResponseSerializer(booking).data,
            status=status.HTTP_200_OK,
        )

    def delete(self, request: Request, booking_id: int) -> Response:
        try:
            self.get_service().delete_booking(booking_id)
        except DomainError as exc:
            return domain_error_to_response(exc)
        return Response(status=status.HTTP_204_NO_CONTENT)


class BookingStatusUpdateAPIView(BaseBookingAPIView):
    """Update the status of a booking following valid state transitions."""

    def patch(self, request: Request, booking_id: int) -> Response:
        serializer = BookingStatusUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            booking = self.get_service().update_booking_status(
                booking_id=booking_id,
                new_status=serializer.validated_data["status"],
            )
        except DomainError as exc:
            return domain_error_to_response(exc)
        return Response(
            BookingResponseSerializer(booking).data,
            status=status.HTTP_200_OK,
        )
