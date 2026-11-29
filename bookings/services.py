from decimal import Decimal
from typing import Iterable, Optional
from apps.common.exceptions import ConflictError, NotFoundError, ValidationError
from apps.users.interfaces import IUserRepository
from .dtos import CreateBookingDTO, UpdateBookingDTO
from .interfaces import IBookingRepository, IBookingService
from .models import Booking


class BookingService(IBookingService):
    """Business logic for bookings with injected booking and user repositories."""

    ALLOWED_TRANSITIONS: dict[str, set[str]] = {
        "PENDING": {"CONFIRMED", "CANCELLED"},
        "CONFIRMED": {"COMPLETED", "CANCELLED"},
        "CANCELLED": set(),
        "COMPLETED": set(),
    }

    VALID_STATUSES = {choice[0] for choice in Booking.STATUS_CHOICES}

    def __init__(
        self,
        booking_repository: IBookingRepository,
        user_repository: IUserRepository,
    ):
        self._booking_repo = booking_repository
        self._user_repo = user_repository

    def create_booking(self, dto: CreateBookingDTO) -> Booking:
        if not dto.package or not dto.package.strip():
            raise ValidationError("Package name is required.")
        if dto.number_of_travelers < 1:
            raise ValidationError("Number of travelers must be at least 1.")
        if dto.total_price < Decimal("0.00"):
            raise ValidationError("Total price cannot be negative.")

        user = self._user_repo.get_by_username(dto.username)
        if user is None:
            raise NotFoundError(f"User '{dto.username}' not found.")

        return self._booking_repo.create(user=user, dto=dto)

    def get_booking(self, booking_id: int) -> Booking:
        booking = self._booking_repo.get_by_id(booking_id)
        if booking is None:
            raise NotFoundError(f"Booking with id {booking_id} not found.")
        return booking

    def list_bookings(
        self,
        username: Optional[str] = None,
        status_filter: Optional[str] = None,
    ) -> Iterable[Booking]:
        if status_filter and status_filter not in self.VALID_STATUSES:
            raise ValidationError(
                f"Invalid status '{status_filter}'. Must be one of {sorted(self.VALID_STATUSES)}."
            )
        return self._booking_repo.list_bookings(
            username=username,
            status_filter=status_filter,
        )

    def update_booking(self, booking_id: int, dto: UpdateBookingDTO) -> Booking:
        booking = self.get_booking(booking_id)
        if booking.status in {"CANCELLED", "COMPLETED"}:
            raise ConflictError(
                f"Cannot modify a booking with status '{booking.status}'."
            )
        if dto.package is not None and not dto.package.strip():
            raise ValidationError("Package name cannot be blank.")
        if dto.number_of_travelers is not None and dto.number_of_travelers < 1:
            raise ValidationError("Number of travelers must be at least 1.")
        if dto.total_price is not None and dto.total_price < Decimal("0.00"):
            raise ValidationError("Total price cannot be negative.")

        return self._booking_repo.update(booking, dto)

    def update_booking_status(self, booking_id: int, new_status: str) -> Booking:
        if new_status not in self.VALID_STATUSES:
            raise ValidationError(
                f"Invalid status '{new_status}'. Must be one of {sorted(self.VALID_STATUSES)}."
            )

        booking = self.get_booking(booking_id)
        if booking.status == new_status:
            return booking

        allowed = self.ALLOWED_TRANSITIONS.get(booking.status, set())
        if new_status not in allowed:
            raise ConflictError(
                f"Cannot transition booking from '{booking.status}' to '{new_status}'."
            )

        return self._booking_repo.update_status(booking, new_status)

    def delete_booking(self, booking_id: int) -> None:
        booking = self.get_booking(booking_id)
        self._booking_repo.delete(booking)
