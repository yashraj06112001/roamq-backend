from typing import Iterable, Optional
from apps.common.exceptions import ConflictError, NotFoundError, ValidationError
from .dtos import CreateUserDTO, UpdateUserDTO
from .interfaces import IUserRepository, IUserService
from .models import CustomUser


class UserService(IUserService):
    """Business logic for user management with injected repository."""

    UNIQUE_FIELDS = ("username", "phone_number", "aadhar_number", "passport_number")

    def __init__(self, user_repository: IUserRepository):
        self._user_repo = user_repository

    def _validate_unique_fields(
        self,
        values: dict[str, Optional[str]],
        exclude_user_id: Optional[int] = None,
    ) -> None:
        for field in self.UNIQUE_FIELDS:
            val = values.get(field)
            if val and self._user_repo.exists_by_unique_field(
                field, val, exclude_user_id=exclude_user_id
            ):
                raise ConflictError(f"A user with this {field} already exists.")

    def create_user(self, dto: CreateUserDTO) -> CustomUser:
        if not dto.username or not dto.username.strip():
            raise ValidationError("Username is required.")
        if not dto.password or len(dto.password) < 8:
            raise ValidationError("Password must be at least 8 characters long.")

        self._validate_unique_fields(
            {
                "username": dto.username,
                "phone_number": dto.phone_number,
                "aadhar_number": dto.aadhar_number,
                "passport_number": dto.passport_number,
            }
        )
        return self._user_repo.create(dto)

    def get_user(self, user_id: int) -> CustomUser:
        user = self._user_repo.get_by_id(user_id)
        if user is None:
            raise NotFoundError(f"User with id {user_id} not found.")
        return user

    def list_users(self) -> Iterable[CustomUser]:
        return self._user_repo.list_all()

    def update_user(self, user_id: int, dto: UpdateUserDTO) -> CustomUser:
        user = self.get_user(user_id)
        self._validate_unique_fields(
            {
                "phone_number": dto.phone_number,
                "aadhar_number": dto.aadhar_number,
                "passport_number": dto.passport_number,
            },
            exclude_user_id=user.id,
        )
        return self._user_repo.update(user, dto)

    def add_credits(self, user_id: int, amount: int) -> CustomUser:
        if amount <= 0:
            raise ValidationError("Credit amount must be a positive integer.")
        user = self.get_user(user_id)
        user.credits += amount
        return self._user_repo.save(user)

    def delete_user(self, user_id: int) -> None:
        user = self.get_user(user_id)
        self._user_repo.delete(user)
