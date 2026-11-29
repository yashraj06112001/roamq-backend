from datetime import datetime
from typing import Iterable, Optional
from apps.common.exceptions import ConflictError, NotFoundError, ValidationError
from .dtos import CreatePackageDTO, UpdatePackageDTO
from .interfaces import IPackageRepository, IPackageService
from .models import Package


class PackageService(IPackageService):
    """Business logic for travel package management with injected repository."""

    VALID_STATUSES = {choice[0] for choice in Package.STATUS_CHOICES}

    def __init__(self, package_repository: IPackageRepository):
        # Inject repository interface so business logic stays decoupled from ORM
        self._package_repo = package_repository

    @staticmethod
    def _validate_non_blank(field_name: str, value: Optional[str]) -> None:
        """Ensure required text fields are not empty or whitespace-only."""
        if not value or not value.strip():
            raise ValidationError(f"{field_name} cannot be blank.")

    @staticmethod
    def _validate_price(price_per_person: int) -> None:
        """Ensure price_per_person is a non-negative integer."""
        if price_per_person < 0:
            raise ValidationError("price_per_person cannot be negative.")

    @staticmethod
    def _validate_duration(
        duration_starting: datetime,
        duration_ending: datetime,
    ) -> None:
        """Ensure the package end datetime is strictly after its start datetime."""
        if duration_ending <= duration_starting:
            raise ValidationError(
                "duration_ending must be strictly after duration_starting."
            )

    def _validate_status(self, status_value: str) -> None:
        """Ensure status is one of the 4 allowed package statuses."""
        if status_value not in self.VALID_STATUSES:
            raise ValidationError(
                f"Invalid status '{status_value}'. Must be one of {sorted(self.VALID_STATUSES)}."
            )

    def create_package(self, dto: CreatePackageDTO) -> Package:
        self._validate_non_blank("package_id", dto.package_id)
        self._validate_non_blank("package_name", dto.package_name)
        self._validate_non_blank("caption", dto.caption)
        self._validate_non_blank("location", dto.location)
        self._validate_non_blank("state", dto.state)
        self._validate_non_blank("short_description", dto.short_description)
        self._validate_non_blank("theme", dto.theme)
        self._validate_price(dto.price_per_person)
        self._validate_duration(dto.duration_starting, dto.duration_ending)
        self._validate_status(dto.status)

        if self._package_repo.exists_by_id(dto.package_id):
            raise ConflictError(
                f"A package with package_id '{dto.package_id}' already exists."
            )

        return self._package_repo.create(dto)

    def get_package(self, package_id: str) -> Package:
        package = self._package_repo.get_by_id(package_id)
        if package is None:
            raise NotFoundError(f"Package with package_id '{package_id}' not found.")
        return package

    def list_packages(
        self,
        status_filter: Optional[str] = None,
        state: Optional[str] = None,
        location: Optional[str] = None,
    ) -> Iterable[Package]:
        if status_filter is not None:
            self._validate_status(status_filter)
        return self._package_repo.list_packages(
            status_filter=status_filter,
            state=state,
            location=location,
        )

    def update_package(self, package_id: str, dto: UpdatePackageDTO) -> Package:
        package = self.get_package(package_id)

        # Validate any updated text fields are not blank
        for field_name in (
            "package_name",
            "caption",
            "location",
            "state",
            "short_description",
            "theme",
        ):
            val = getattr(dto, field_name)
            if val is not None:
                self._validate_non_blank(field_name, val)

        if dto.price_per_person is not None:
            self._validate_price(dto.price_per_person)
        if dto.status is not None:
            self._validate_status(dto.status)

        # Validate resulting duration window after merging partial updates
        effective_start = (
            dto.duration_starting
            if dto.duration_starting is not None
            else package.duration_starting
        )
        effective_end = (
            dto.duration_ending
            if dto.duration_ending is not None
            else package.duration_ending
        )
        self._validate_duration(effective_start, effective_end)

        return self._package_repo.update(package, dto)

    def update_package_status(self, package_id: str, new_status: str) -> Package:
        self._validate_status(new_status)
        package = self.get_package(package_id)
        package.status = new_status
        return self._package_repo.save(
            package, update_fields=["status", "updated_at"]
        )

    def delete_package(self, package_id: str) -> None:
        package = self.get_package(package_id)
        self._package_repo.delete(package)
