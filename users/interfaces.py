from abc import ABC, abstractmethod
from typing import Iterable, Optional
from .dtos import CreateUserDTO, UpdateUserDTO
from .models import CustomUser


class IUserRepository(ABC):
    """Data-access contract for CustomUser persistence."""

    @abstractmethod
    def get_by_id(self, user_id: int) -> Optional[CustomUser]:
        """Fetch a user by primary key, or None if not found."""

    @abstractmethod
    def get_by_username(self, username: str) -> Optional[CustomUser]:
        """Fetch a user by username, or None if not found."""

    @abstractmethod
    def list_all(self, role_filter: Optional[str] = None) -> Iterable[CustomUser]:
        """Return all users, optionally filtered by role."""

    @abstractmethod
    def exists_by_unique_field(
        self, field_name: str, value: str, exclude_user_id: Optional[int] = None
    ) -> bool:
        """Check whether a unique field value is already taken."""

    @abstractmethod
    def create(self, dto: CreateUserDTO) -> CustomUser:
        """Persist and return a new user."""

    @abstractmethod
    def update(self, user: CustomUser, dto: UpdateUserDTO) -> CustomUser:
        """Apply partial updates to an existing user and persist."""

    @abstractmethod
    def save(self, user: CustomUser) -> CustomUser:
        """Persist changes on a user instance."""

    @abstractmethod
    def delete(self, user: CustomUser) -> None:
        """Delete a user."""


class IUserService(ABC):
    """Business-logic contract for user operations."""

    @abstractmethod
    def create_user(self, dto: CreateUserDTO) -> CustomUser:
        """Validate business rules and create a new user."""

    @abstractmethod
    def get_user(self, user_id: int) -> CustomUser:
        """Retrieve a user by ID or raise NotFoundError."""

    @abstractmethod
    def list_users(self, role_filter: Optional[str] = None) -> Iterable[CustomUser]:
        """List all users, optionally filtered by role."""

    @abstractmethod
    def update_user(self, user_id: int, dto: UpdateUserDTO) -> CustomUser:
        """Validate and update an existing user's profile fields."""

    @abstractmethod
    def change_user_role(
        self,
        target_user_id: int,
        new_role: str,
        requesting_user: CustomUser,
    ) -> CustomUser:
        """
        Change the role of target_user_id to new_role.
        Only a superadmin may call this.
        Raises ValidationError if new_role is invalid.
        Raises ConflictError if a superadmin tries to demote themselves.
        """

    @abstractmethod
    def add_credits(self, user_id: int, amount: int) -> CustomUser:
        """Add credits to a user's balance."""

    @abstractmethod
    def delete_user(self, user_id: int) -> None:
        """Delete a user by ID."""
