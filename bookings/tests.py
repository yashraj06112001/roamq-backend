from decimal import Decimal
from typing import Iterable, Optional
from django.test import SimpleTestCase
from apps.common.exceptions import ConflictError, NotFoundError, ValidationError
from apps.users.dtos import CreateUserDTO
from apps.users.tests import InMemoryUserRepository
from apps.users.models import CustomUser
from .dtos import CreateBookingDTO, UpdateBookingDTO
from .interfaces import IBookingRepository
from .models import Booking
from .services import BookingService


class InMemoryBookingRepository(IBookingRepository):
    """Fake repository for unit-testing BookingService in isolation via DI."""

    def __init__(self):
        self._bookings: dict[int, Booking] = {}
        self._next_id = 1

    def get_by_id(self, booking_id: int) -> Optional[Booking]:
        return self._bookings.get(booking_id)

    def list_bookings(
        self,
        username: Optional[str] = None,
        status_filter: Optional[str] = None,
    ) -> Iterable[Booking]:
        items = list(self._bookings.values())
        if username:
            items = [b for b in items if b.user.username == username]
        if status_filter:
            items = [b for b in items if b.status == status_filter]
        return items

    def create(self, user: CustomUser, dto: CreateBookingDTO) -> Booking:
        booking = Booking(
            id=self._next_id,
            user=user,
            package=dto.package,
            status="PENDING",
            travel_date=dto.travel_date,
            number_of_travelers=dto.number_of_travelers,
            total_price=dto.total_price,
            notes=dto.notes,
        )
        self._bookings[self._next_id] = booking
        self._next_id += 1
        return booking

    def update(self, booking: Booking, dto: UpdateBookingDTO) -> Booking:
        for field in ("package", "travel_date", "number_of_travelers", "total_price", "notes"):
            val = getattr(dto, field)
            if val is not None:
                setattr(booking, field, val)
        return booking

    def update_status(self, booking: Booking, new_status: str) -> Booking:
        booking.status = new_status
        return booking

    def delete(self, booking: Booking) -> None:
        self._bookings.pop(booking.id, None)


class BookingServiceTest(SimpleTestCase):
    def setUp(self):
        self.user_repo = InMemoryUserRepository()
        self.booking_repo = InMemoryBookingRepository()
        self.user = self.user_repo.create(
            CreateUserDTO(username="traveler1", password="strongpassword")
        )
        self.service = BookingService(
            booking_repository=self.booking_repo,
            user_repository=self.user_repo,
        )

    def test_create_booking_for_existing_user(self):
        booking = self.service.create_booking(
            CreateBookingDTO(
                username="traveler1",
                package="Himalayan Trek",
                number_of_travelers=2,
                total_price=Decimal("1500.00"),
            )
        )
        self.assertEqual(booking.username, "traveler1")
        self.assertEqual(booking.status, "PENDING")

    def test_create_booking_unknown_user_raises_not_found(self):
        with self.assertRaises(NotFoundError):
            self.service.create_booking(
                CreateBookingDTO(username="nobody", package="Goa Trip")
            )

    def test_valid_and_invalid_status_transitions(self):
        booking = self.service.create_booking(
            CreateBookingDTO(username="traveler1", package="Kerala Tour")
        )
        confirmed = self.service.update_booking_status(booking.id, "CONFIRMED")
        self.assertEqual(confirmed.status, "CONFIRMED")

        completed = self.service.update_booking_status(booking.id, "COMPLETED")
        self.assertEqual(completed.status, "COMPLETED")

        with self.assertRaises(ConflictError):
            self.service.update_booking_status(booking.id, "CANCELLED")

    def test_invalid_travelers_raises_validation_error(self):
        with self.assertRaises(ValidationError):
            self.service.create_booking(
                CreateBookingDTO(
                    username="traveler1",
                    package="Ladakh Ride",
                    number_of_travelers=0,
                )
            )
