from apps.users.dependencies import get_user_repository
from .interfaces import IBookingRepository, IBookingService
from .repositories import DjangoBookingRepository
from .services import BookingService


def get_booking_repository() -> IBookingRepository:
    return DjangoBookingRepository()


def get_booking_service() -> IBookingService:
    return BookingService(
        booking_repository=get_booking_repository(),
        user_repository=get_user_repository(),
    )
