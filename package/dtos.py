from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass(frozen=True)
class CreatePackageDTO:
    """Immutable data transfer object for creating a new Package."""

    package_id: str
    package_name: str
    caption: str
    price_per_person: int
    location: str
    state: str
    short_description: str
    theme: str
    duration_starting: datetime
    duration_ending: datetime
    status: str = "active"


@dataclass(frozen=True)
class UpdatePackageDTO:
    """Immutable data transfer object for partially updating an existing Package."""

    package_name: Optional[str] = None
    caption: Optional[str] = None
    price_per_person: Optional[int] = None
    location: Optional[str] = None
    state: Optional[str] = None
    short_description: Optional[str] = None
    theme: Optional[str] = None
    duration_starting: Optional[datetime] = None
    duration_ending: Optional[datetime] = None
    status: Optional[str] = None
