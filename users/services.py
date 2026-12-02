from typing import Iterable, Optional
from apps.common.exceptions import ConflictError, NotFoundError, ValidationError
from .dtos import CreateUserDTO, UpdateUserDTO
from .interfaces import IUserRepository, IUserService
from .models import CustomUser


class UserService(IUserService):
    """
    Business logic for user management with injected repository.

    Role-change rules enforced here (service layer):
        - Only a superadmin can assign/change roles.
        - A superadmin cannot demote their own role (self-demotion prevention).
        - Roles must be one of: user, admin, superadmin.
    """

    UNIQUE_FIELDS = ("username", "phone_number", "aadhar_number", "passport_number")
    VALID_ROLES = {CustomUser.ROLE_USER, CustomUser.ROLE_ADMIN, CustomUser.ROLE_SUPERADMIN}

    def __init__(self, user_repository: IUserRepository):
        self._user_repo = user_repository

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _validate_unique_fields(
        self,
        values: dict[str, Optional[str]],
        exclude_user_id: Optional[int] = None,
    ) -> None:
        """Raise ConflictError when any unique field value is already taken."""
        for field in self.UNIQUE_FIELDS:
            val = values.get(field)
            if val and self._user_repo.exists_by_unique_field(
                field, val, exclude_user_id=exclude_user_id
            ):
                raise ConflictError(f"A user with this {field} already exists.")

    # ------------------------------------------------------------------
    # IUserService implementation
    # ------------------------------------------------------------------

    def create_user(self, dto: CreateUserDTO) -> CustomUser:
        """
        Validate and persist a new user.
        The role in the DTO is accepted as-is here; callers (views/auth service)
        are responsible for ensuring only superadmins supply elevated roles.
        """
        if not dto.username or not dto.username.strip():
            raise ValidationError("Username is required.")
        if not dto.password or len(dto.password) < 8:
            raise ValidationError("Password must be at least 8 characters long.")
        if dto.role not in self.VALID_ROLES:
            raise ValidationError(
                f"Invalid role '{dto.role}'. Must be one of {sorted(self.VALID_ROLES)}."
            )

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

    def list_users(self, role_filter: Optional[str] = None) -> Iterable[CustomUser]:
        """Return users, optionally filtered by role (user / admin / superadmin)."""
        if role_filter is not None and role_filter not in self.VALID_ROLES:
            raise ValidationError(
                f"Invalid role filter '{role_filter}'. "
                f"Must be one of {sorted(self.VALID_ROLES)}."
            )
        return self._user_repo.list_all(role_filter=role_filter)

    def update_user(self, user_id: int, dto: UpdateUserDTO) -> CustomUser:
        """Update profile fields only. Role changes must go through change_user_role."""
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

    def change_user_role(
        self,
        target_user_id: int,
        new_role: str,
        requesting_user: CustomUser,
    ) -> CustomUser:
        """
        Assign a new role to target_user_id.

        Access control:
            - Only superadmins may call this.
            - A superadmin cannot demote themselves (protects the system from
              accidentally having zero superadmins).
        """
        # Gate: only superadmin may change roles
        if not requesting_user.is_superadmin:
            raise ValidationError(
                "Only a superadmin can change user roles."
            )

        if new_role not in self.VALID_ROLES:
            raise ValidationError(
                f"Invalid role '{new_role}'. Must be one of {sorted(self.VALID_ROLES)}."
            )

        target_user = self.get_user(target_user_id)

        # Prevent self-demotion by the only/current superadmin
        if target_user.id == requesting_user.id and new_role != CustomUser.ROLE_SUPERADMIN:
            raise ConflictError(
                "A superadmin cannot demote their own role. "
                "Have another superadmin do this."
            )

        target_user.role = new_role
        return self._user_repo.save(target_user)

    def add_credits(self, user_id: int, amount: int) -> CustomUser:
        if amount <= 0:
            raise ValidationError("Credit amount must be a positive integer.")
        user = self.get_user(user_id)
        user.credits += amount
        return self._user_repo.save(user)

    def delete_user(self, user_id: int) -> None:
        user = self.get_user(user_id)
        self._user_repo.delete(user)
