from apps.users.dependencies import get_user_repository
from .interfaces import IGuestRepository, IGuestService
from .repositories import DjangoGuestRepository
from .services import GuestService


def get_guest_repository() -> IGuestRepository:
    """Factory returning the concrete Guest repository implementation."""
    return DjangoGuestRepository()


def get_guest_service() -> IGuestService:
    """Composition root wiring GuestService with its repository dependencies."""
    return GuestService(
        guest_repository=get_guest_repository(),
        user_repository=get_user_repository(),
    )
