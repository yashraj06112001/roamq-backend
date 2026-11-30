from apps.users.dependencies import get_user_service
from .interfaces import IAuthService
from .services import JWTAuthService


def get_auth_service() -> IAuthService:
    """
    Composition root for the auth service.
    Wires JWTAuthService with the injected user service.
    This is the only place where concrete implementations are instantiated.
    """
    return JWTAuthService(user_service=get_user_service())
