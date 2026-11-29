from abc import ABC, abstractmethod
from typing import Iterable, Optional
from apps.users.models import CustomUser
from .dtos import CreateBookingDTO, UpdateBookingDTO
from .models import Booking


class IBookingRepository(ABC):
    """Data-access contract for Booking persistence."""

    @abstractmethod
    def get_by_id(self, booking_id: int) -> Optional[Booking]:
        """Fetch a booking by primary key, or None if not found."""

    @abstractmethod
    def list_bookings(
        self,
        username: Optional[str] = None,
        status_filter: Optional[str] = None,
    ) -> Iterable[Booking]:
        """List bookings with optional username and status filters."""

    @abstractmethod
    def create(self, user: CustomUser, dto: CreateBookingDTO) -> Booking:
        """Persist and return a new booking."""

    @abstractmethod
    def update(self, booking: Booking, dto: UpdateBookingDTO) -> Booking:
        """Apply partial updates to an existing booking and persist."""

    @abstractmethod
    def update_status(self, booking: Booking, new_status: str) -> Booking:
        """Update and persist the booking status."""

    @abstractmethod
    def delete(self, booking: Booking) -> None:
        """Delete a booking."""


class IBookingService(ABC):
    """Business-logic contract for booking operations."""

    @abstractmethod
    def create_booking(self, dto: CreateBookingDTO) -> Booking:
        """Validate user and booking rules, then create a booking."""

    @abstractmethod
    def get_booking(self, booking_id: int) -> Booking:
        """Retrieve a booking by ID or raise NotFoundError."""

    @abstractmethod
    def list_bookings(
        self,
        username: Optional[str] = None,
        status_filter: Optional[str] = None,
    ) -> Iterable[Booking]:
        """List bookings with optional filters."""

    @abstractmethod
    def update_booking(self, booking_id: int, dto: UpdateBookingDTO) -> Booking:
        """Update booking details if business rules allow."""

    @abstractmethod
    def update_booking_status(self, booking_id: int, new_status: str) -> Booking:
        """Validate status transition and update booking status."""

    @abstractmethod
    def delete_booking(self, booking_id: int) -> None:
        """Delete a booking by ID."""
