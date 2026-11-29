from abc import ABC, abstractmethod
from typing import Iterable, Optional
from apps.users.models import CustomUser
from .dtos import CreateGuestDTO, UpdateGuestDTO
from .models import Guest


class IGuestRepository(ABC):
    """Data-access contract for Guest persistence."""

    @abstractmethod
    def get_by_id(self, guest_id: int) -> Optional[Guest]:
        """Fetch a guest by primary key (guest_id), or None if not found."""

    @abstractmethod
    def list_guests(
        self,
        team_lead_id: Optional[int] = None,
        package_id: Optional[str] = None,
        status_filter: Optional[str] = None,
        attendence: Optional[bool] = None,
    ) -> Iterable[Guest]:
        """List guests with optional filtering by team_lead, package_id, status, and attendence."""

    @abstractmethod
    def create(self, team_lead: CustomUser, dto: CreateGuestDTO) -> Guest:
        """Persist and return a new Guest record."""

    @abstractmethod
    def update(
        self,
        guest: Guest,
        dto: UpdateGuestDTO,
        team_lead: Optional[CustomUser] = None,
    ) -> Guest:
        """Apply partial updates to an existing Guest and persist."""

    @abstractmethod
    def save(self, guest: Guest, update_fields: Optional[list[str]] = None) -> Guest:
        """Persist changes on a Guest instance."""

    @abstractmethod
    def delete(self, guest: Guest) -> None:
        """Delete a Guest record."""


class IGuestService(ABC):
    """Business-logic contract for Guest operations."""

    @abstractmethod
    def create_guest(self, dto: CreateGuestDTO) -> Guest:
        """Validate business rules and create a new guest."""

    @abstractmethod
    def get_guest(self, guest_id: int) -> Guest:
        """Retrieve a guest by guest_id or raise NotFoundError."""

    @abstractmethod
    def list_guests(
        self,
        team_lead_id: Optional[int] = None,
        package_id: Optional[str] = None,
        status_filter: Optional[str] = None,
        attendence: Optional[bool] = None,
    ) -> Iterable[Guest]:
        """List guests matching optional filters."""

    @abstractmethod
    def update_guest(self, guest_id: int, dto: UpdateGuestDTO) -> Guest:
        """Validate invariants and partially update a guest."""

    @abstractmethod
    def update_status(self, guest_id: int, new_status: str) -> Guest:
        """Update a guest's active/deactive status."""

    @abstractmethod
    def mark_attendence(self, guest_id: int, attendence: bool) -> Guest:
        """Mark whether the guest has reached or not."""

    @abstractmethod
    def delete_guest(self, guest_id: int) -> None:
        """Delete a guest by guest_id."""
