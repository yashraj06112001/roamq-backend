from typing import Iterable, Optional
from .dtos import CreatePackageDTO, UpdatePackageDTO
from .interfaces import IPackageRepository
from .models import Package


class DjangoPackageRepository(IPackageRepository):
    """Django ORM implementation of IPackageRepository."""

    def get_by_id(self, package_id: str) -> Optional[Package]:
        return Package.objects.filter(package_id=package_id).first()

    def exists_by_id(self, package_id: str) -> bool:
        return Package.objects.filter(package_id=package_id).exists()

    def list_packages(
        self,
        status_filter: Optional[str] = None,
        state: Optional[str] = None,
        location: Optional[str] = None,
    ) -> Iterable[Package]:
        qs = Package.objects.all()
        if status_filter:
            qs = qs.filter(status=status_filter)
        if state:
            qs = qs.filter(state__iexact=state)
        if location:
            qs = qs.filter(location__icontains=location)
        return qs

    def create(self, dto: CreatePackageDTO) -> Package:
        return Package.objects.create(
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

    def update(self, package: Package, dto: UpdatePackageDTO) -> Package:
        updatable_fields = (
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
        )
        for field in updatable_fields:
            value = getattr(dto, field)
            if value is not None:
                setattr(package, field, value)

        package.save()
        return package

    def save(self, package: Package, update_fields: Optional[list[str]] = None) -> Package:
        package.save(update_fields=update_fields)
        return package

    def delete(self, package: Package) -> None:
        package.delete()
