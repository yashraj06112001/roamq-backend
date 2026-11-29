from typing import Iterable, Optional
from apps.users.models import CustomUser
from .dtos import CreateBookingDTO, UpdateBookingDTO
from .interfaces import IBookingRepository
from .models import Booking


class DjangoBookingRepository(IBookingRepository):
    """Django ORM implementation of IBookingRepository."""

    def get_by_id(self, booking_id: int) -> Optional[Booking]:
        return Booking.objects.select_related("user").filter(id=booking_id).first()

    def list_bookings(
        self,
        username: Optional[str] = None,
        status_filter: Optional[str] = None,
    ) -> Iterable[Booking]:
        qs = Booking.objects.select_related("user").all()
        if username:
            qs = qs.filter(user__username=username)
        if status_filter:
            qs = qs.filter(status=status_filter)
        return qs

    def create(self, user: CustomUser, dto: CreateBookingDTO) -> Booking:
        return Booking.objects.create(
            user=user,
            package=dto.package,
            travel_date=dto.travel_date,
            number_of_travelers=dto.number_of_travelers,
            total_price=dto.total_price,
            notes=dto.notes,
        )

    def update(self, booking: Booking, dto: UpdateBookingDTO) -> Booking:
        updatable_fields = (
            "package",
            "travel_date",
            "number_of_travelers",
            "total_price",
            "notes",
        )
        for field in updatable_fields:
            value = getattr(dto, field)
            if value is not None:
                setattr(booking, field, value)
        booking.save()
        return booking

    def update_status(self, booking: Booking, new_status: str) -> Booking:
        booking.status = new_status
        booking.save(update_fields=["status", "updated_at"])
        return booking

    def delete(self, booking: Booking) -> None:
        booking.delete()
