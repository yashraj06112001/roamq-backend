from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class CreateGuestDTO:
    """Immutable data transfer object for creating a new Guest."""

    name: str
    team_lead_id: int
    package_id: str
    phone_number: str
    aadharcard_number: Optional[str] = None
    pancard_number: Optional[str] = None
    alternate_phone_number: Optional[str] = None
    status: str = "active"
    attendence: bool = False


@dataclass(frozen=True)
class UpdateGuestDTO:
    """Immutable data transfer object for partially updating an existing Guest."""

    name: Optional[str] = None
    team_lead_id: Optional[int] = None
    package_id: Optional[str] = None
    phone_number: Optional[str] = None
    aadharcard_number: Optional[str] = None
    pancard_number: Optional[str] = None
    alternate_phone_number: Optional[str] = None
    status: Optional[str] = None
    attendence: Optional[bool] = None
