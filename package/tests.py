from datetime import datetime, timezone
from typing import Iterable, Optional
from django.test import SimpleTestCase
from apps.common.exceptions import ConflictError, NotFoundError, ValidationError
from .dtos import CreatePackageDTO, UpdatePackageDTO
from .interfaces import IPackageRepository
from .models import Package
from .services import PackageService


class InMemoryPackageRepository(IPackageRepository):
    """In-memory fake repository for unit-testing PackageService via DI."""

    def __init__(self):
        self._packages: dict[str, Package] = {}

    def get_by_id(self, package_id: str) -> Optional[Package]:
        return self._packages.get(package_id)

    def exists_by_id(self, package_id: str) -> bool:
        return package_id in self._packages

    def list_packages(
        self,
        status_filter: Optional[str] = None,
        state: Optional[str] = None,
        location: Optional[str] = None,
    ) -> Iterable[Package]:
        items = list(self._packages.values())
        if status_filter:
            items = [p for p in items if p.status == status_filter]
        if state:
            items = [p for p in items if p.state.lower() == state.lower()]
        if location:
            items = [p for p in items if location.lower() in p.location.lower()]
        return items

    def create(self, dto: CreatePackageDTO) -> Package:
        package = Package(
            package_id=dto.package_id,
            package_name=dto.package_name,
            caption=dto.caption,
            price_per_person=dto.price_per_person,
            location=dto.location,
            state=dto.state,
            short_description=dto.short_description,
            theme=dto.theme,
            duration_starting=dto.duration_starting,
            duration_ending=dto.duration_ending,
            status=dto.status,
        )
        self._packages[dto.package_id] = package
        return package

    def update(self, package: Package, dto: UpdatePackageDTO) -> Package:
        for field in (
            "package_name",
            "caption",
            "price_per_person",
            "location",
            "state",
            "short_description",
            "theme",
            "duration_starting",
            "duration_ending",
            "status",
        ):
            val = getattr(dto, field)
            if val is not None:
                setattr(package, field, val)
        return package

    def save(self, package: Package, update_fields: Optional[list[str]] = None) -> Package:
        self._packages[package.package_id] = package
        return package

    def delete(self, package: Package) -> None:
        self._packages.pop(package.package_id, None)


class PackageServiceTest(SimpleTestCase):
    """Unit tests covering PackageService business rules and invariants."""

    def setUp(self):
        self.repo = InMemoryPackageRepository()
        self.service = PackageService(package_repository=self.repo)
        self.start_dt = datetime(2026, 12, 10, 9, 0, tzinfo=timezone.utc)
        self.end_dt = datetime(2026, 12, 15, 18, 0, tzinfo=timezone.utc)

    def _sample_dto(self, package_id: str = "PKG-MAN-001") -> CreatePackageDTO:
        return CreatePackageDTO(
            package_id=package_id,
            package_name="Manali Snow Retreat",
            caption="5 days in the snow-capped Himalayas",
            price_per_person=12500,
            location="Manali",
            state="Himachal Pradesh",
            short_description="Full itinerary covering Solang Valley, Rohtang, and Old Manali.",
            theme="Adventure & Mountains",
            duration_starting=self.start_dt,
            duration_ending=self.end_dt,
            status="going to happen",
        )

    def test_create_and_get_package(self):
        created = self.service.create_package(self._sample_dto())
        fetched = self.service.get_package("PKG-MAN-001")
        self.assertEqual(fetched.package_name, "Manali Snow Retreat")
        self.assertEqual(created.status, "going to happen")

    def test_duplicate_package_id_raises_conflict(self):
        self.service.create_package(self._sample_dto())
        with self.assertRaises(ConflictError):
            self.service.create_package(self._sample_dto())

    def test_invalid_duration_raises_validation_error(self):
        bad_dto = CreatePackageDTO(
            package_id="PKG-BAD-001",
            package_name="Invalid Trip",
            caption="Ends before start",
            price_per_person=5000,
            location="Goa",
            state="Goa",
            short_description="Test description",
            theme="Beach",
            duration_starting=self.end_dt,
            duration_ending=self.start_dt,
            status="active",
        )
        with self.assertRaises(ValidationError):
            self.service.create_package(bad_dto)

    def test_update_status_validates_allowed_choices(self):
        self.service.create_package(self._sample_dto())
        updated = self.service.update_package_status("PKG-MAN-001", "completed")
        self.assertEqual(updated.status, "completed")

        with self.assertRaises(ValidationError):
            self.service.update_package_status("PKG-MAN-001", "archived")

    def test_get_missing_package_raises_not_found(self):
        with self.assertRaises(NotFoundError):
            self.service.get_package("PKG-DOES-NOT-EXIST")
