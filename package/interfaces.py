from abc import ABC, abstractmethod
from typing import Iterable, Optional
from .dtos import CreatePackageDTO, UpdatePackageDTO
from .models import Package


class IPackageRepository(ABC):
    """Data-access contract for Package persistence."""

    @abstractmethod
    def get_by_id(self, package_id: str) -> Optional[Package]:
        """Fetch a package by its primary key (package_id), or None if not found."""

    @abstractmethod
    def exists_by_id(self, package_id: str) -> bool:
        """Check whether a package with the given package_id already exists."""

    @abstractmethod
    def list_packages(
        self,
        status_filter: Optional[str] = None,
        state: Optional[str] = None,
        location: Optional[str] = None,
    ) -> Iterable[Package]:
        """List packages with optional filtering by status, state, or location."""

    @abstractmethod
    def create(self, dto: CreatePackageDTO) -> Package:
        """Persist and return a new Package record."""

    @abstractmethod
    def update(self, package: Package, dto: UpdatePackageDTO) -> Package:
        """Apply partial updates to an existing Package and persist."""

    @abstractmethod
    def save(self, package: Package, update_fields: Optional[list[str]] = None) -> Package:
        """Persist changes on a Package instance."""

    @abstractmethod
    def delete(self, package: Package) -> None:
        """Delete a Package record."""


class IPackageService(ABC):
    """Business-logic contract for Package operations."""

    @abstractmethod
    def create_package(self, dto: CreatePackageDTO) -> Package:
        """Validate business rules and create a new package."""

    @abstractmethod
    def get_package(self, package_id: str) -> Package:
        """Retrieve a package by package_id or raise NotFoundError."""

    @abstractmethod
    def list_packages(
        self,
        status_filter: Optional[str] = None,
        state: Optional[str] = None,
        location: Optional[str] = None,
    ) -> Iterable[Package]:
        """List packages matching optional filters."""

    @abstractmethod
    def update_package(self, package_id: str, dto: UpdatePackageDTO) -> Package:
        """Validate invariants and partially update a package."""

    @abstractmethod
    def update_package_status(self, package_id: str, new_status: str) -> Package:
        """Update a package's lifecycle status."""

    @abstractmethod
    def delete_package(self, package_id: str) -> None:
        """Delete a package by package_id."""
