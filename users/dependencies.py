from .interfaces import IUserRepository, IUserService
from .repositories import DjangoUserRepository
from .services import UserService


def get_user_repository() -> IUserRepository:
    return DjangoUserRepository()


def get_user_service() -> IUserService:
    return UserService(user_repository=get_user_repository())
