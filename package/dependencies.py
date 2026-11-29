from .interfaces import IPackageRepository, IPackageService
from .repositories import DjangoPackageRepository
from .services import PackageService


def get_package_repository() -> IPackageRepository:
    """Factory returning the concrete Package repository implementation."""
    return DjangoPackageRepository()


def get_package_service() -> IPackageService:
    """Composition root wiring PackageService with its repository dependency."""
    return PackageService(package_repository=get_package_repository())
