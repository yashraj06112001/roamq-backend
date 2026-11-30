from typing import Optional
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.exceptions import DomainError
from apps.common.http import domain_error_to_response
from .dependencies import get_guest_service
from .interfaces import IGuestService
from .serializers import (
    GuestAttendenceUpdateSerializer,
    GuestCreateSerializer,
    GuestResponseSerializer,
    GuestStatusUpdateSerializer,
    GuestUpdateSerializer,
)


class BaseGuestAPIView(APIView):
    """
    Base view supporting constructor dependency injection for IGuestService.
    All guest endpoints require a valid JWT access token.
    """
    permission_classes = [IsAuthenticated]

    guest_service: Optional[IGuestService] = None

    def __init__(self, guest_service: Optional[IGuestService] = None, **kwargs):
        super().__init__(**kwargs)
        self._guest_service = guest_service

    def get_service(self) -> IGuestService:
        """Return injected service instance or fall back to the DI container."""
        return self._guest_service or self.guest_service or get_guest_service()


class GuestListCreateAPIView(BaseGuestAPIView):
    """List guests (with optional filters) or register a new guest."""

    @staticmethod
    def _parse_optional_bool(raw_value: Optional[str]) -> Optional[bool]:
        """Parse query-param boolean strings ('true'/'false') safely."""
        if raw_value is None:
            return None
        lowered = raw_value.strip().lower()
        if lowered in {"true", "1", "yes"}:
            return True
        if lowered in {"false", "0", "no"}:
            return False
        return None

    def get(self, request: Request) -> Response:
        # Optional query parameters for filtering guest lists
        raw_team_lead_id = request.query_params.get("team_lead")
        team_lead_id: Optional[int] = None
        if raw_team_lead_id is not None:
            try:
                team_lead_id = int(raw_team_lead_id)
            except ValueError:
                return Response(
                    {"detail": "team_lead must be a valid integer ID."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        package_id = request.query_params.get("package_id")
        status_filter = request.query_params.get("status")
        attendence = self._parse_optional_bool(request.query_params.get("attendence"))

        try:
            guests = self.get_service().list_guests(
                team_lead_id=team_lead_id,
                package_id=package_id,
                status_filter=status_filter,
                attendence=attendence,
            )
        except DomainError as exc:
            return domain_error_to_response(exc)

        serializer = GuestResponseSerializer(guests, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request: Request) -> Response:
        serializer = GuestCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            guest = self.get_service().create_guest(serializer.to_dto())
        except DomainError as exc:
            return domain_error_to_response(exc)
        return Response(
            GuestResponseSerializer(guest).data,
            status=status.HTTP_201_CREATED,
        )


class GuestDetailAPIView(BaseGuestAPIView):
    """Retrieve, partially update, or delete a specific guest by guest_id."""

    def get(self, request: Request, guest_id: int) -> Response:
        try:
            guest = self.get_service().get_guest(guest_id)
        except DomainError as exc:
            return domain_error_to_response(exc)
        return Response(
            GuestResponseSerializer(guest).data,
            status=status.HTTP_200_OK,
        )

    def patch(self, request: Request, guest_id: int) -> Response:
        serializer = GuestUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        try:
            guest = self.get_service().update_guest(guest_id, serializer.to_dto())
        except DomainError as exc:
            return domain_error_to_response(exc)
        return Response(
            GuestResponseSerializer(guest).data,
            status=status.HTTP_200_OK,
        )

    def delete(self, request: Request, guest_id: int) -> Response:
        try:
            self.get_service().delete_guest(guest_id)
        except DomainError as exc:
            return domain_error_to_response(exc)
        return Response(status=status.HTTP_204_NO_CONTENT)


class GuestStatusUpdateAPIView(BaseGuestAPIView):
    """Toggle/update a guest's status ('active' or 'deactive')."""

    def patch(self, request: Request, guest_id: int) -> Response:
        serializer = GuestStatusUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            guest = self.get_service().update_status(
                guest_id=guest_id,
                new_status=serializer.validated_data["status"],
            )
        except DomainError as exc:
            return domain_error_to_response(exc)
        return Response(
            GuestResponseSerializer(guest).data,
            status=status.HTTP_200_OK,
        )


class GuestAttendenceUpdateAPIView(BaseGuestAPIView):
    """Mark whether a guest has reached (attendence=True/False)."""

    def patch(self, request: Request, guest_id: int) -> Response:
        serializer = GuestAttendenceUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            guest = self.get_service().mark_attendence(
                guest_id=guest_id,
                attendence=serializer.validated_data["attendence"],
            )
        except DomainError as exc:
            return domain_error_to_response(exc)
        return Response(
            GuestResponseSerializer(guest).data,
            status=status.HTTP_200_OK,
        )
