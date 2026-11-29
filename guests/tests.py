from typing import Iterable, Optional
from django.test import SimpleTestCase
from apps.common.exceptions import NotFoundError, ValidationError
from apps.users.dtos import CreateUserDTO
from apps.users.models import CustomUser
from apps.users.tests import InMemoryUserRepository
from .dtos import CreateGuestDTO, UpdateGuestDTO
from .interfaces import IGuestRepository
from .models import Guest
from .services import GuestService


class InMemoryGuestRepository(IGuestRepository):
    """In-memory fake repository for unit-testing GuestService via DI."""

    def __init__(self):
        self._guests: dict[int, Guest] = {}
        self._next_id = 1

    def get_by_id(self, guest_id: int) -> Optional[Guest]:
        return self._guests.get(guest_id)

    def list_guests(
        self,
        team_lead_id: Optional[int] = None,
        package_id: Optional[str] = None,
        status_filter: Optional[str] = None,
        attendence: Optional[bool] = None,
    ) -> Iterable[Guest]:
        items = list(self._guests.values())
        if team_lead_id is not None:
            items = [g for g in items if g.team_lead_id == team_lead_id]
        if package_id:
            items = [g for g in items if g.package_id == package_id]
        if status_filter:
            items = [g for g in items if g.status == status_filter]
        if attendence is not None:
            items = [g for g in items if g.attendence == attendence]
        return items

    def create(self, team_lead: CustomUser, dto: CreateGuestDTO) -> Guest:
        guest = Guest(
            guest_id=self._next_id,
            name=dto.name,
            aadharcard_number=dto.aadharcard_number,
            pancard_number=dto.pancard_number,
            team_lead=team_lead,
            package_id=dto.package_id,
            phone_number=dto.phone_number,
            alternate_phone_number=dto.alternate_phone_number,
            status=dto.status,
            attendence=dto.attendence,
        )
        self._guests[self._next_id] = guest
        self._next_id += 1
        return guest

    def update(
        self,
        guest: Guest,
        dto: UpdateGuestDTO,
        team_lead: Optional[CustomUser] = None,
    ) -> Guest:
        if team_lead is not None:
            guest.team_lead = team_lead
        for field in (
            "name",
            "aadharcard_number",
            "pancard_number",
            "package_id",
            "phone_number",
            "alternate_phone_number",
            "status",
            "attendence",
        ):
            val = getattr(dto, field)
            if val is not None:
                setattr(guest, field, val)
        return guest

    def save(self, guest: Guest, update_fields: Optional[list[str]] = None) -> Guest:
        self._guests[guest.guest_id] = guest
        return guest

    def delete(self, guest: Guest) -> None:
        self._guests.pop(guest.guest_id, None)


class GuestServiceTest(SimpleTestCase):
    """Unit tests covering GuestService business rules and invariants."""

    def setUp(self):
        self.user_repo = InMemoryUserRepository()
        self.guest_repo = InMemoryGuestRepository()
        self.team_lead = self.user_repo.create(
            CreateUserDTO(username="lead1", password="strongpassword")
        )
        self.service = GuestService(
            guest_repository=self.guest_repo,
            user_repository=self.user_repo,
        )

    def test_create_guest_with_aadhar_only(self):
        guest = self.service.create_guest(
            CreateGuestDTO(
                name="Rohan Sharma",
                aadharcard_number="123456789012",
                team_lead_id=self.team_lead.id,
                package_id="PKG-HIM-001",
                phone_number="9876543210",
                alternate_phone_number="9123456789",
            )
        )
        self.assertEqual(guest.guest_id, 1)
        self.assertEqual(guest.status, "active")
        self.assertFalse(guest.attendence)

    def test_create_guest_without_aadhar_or_pan_raises_validation_error(self):
        with self.assertRaises(ValidationError):
            self.service.create_guest(
                CreateGuestDTO(
                    name="Rohan Sharma",
                    team_lead_id=self.team_lead.id,
                    package_id="PKG-HIM-001",
                    phone_number="9876543210",
                )
            )

    def test_same_alternate_phone_raises_validation_error(self):
        with self.assertRaises(ValidationError):
            self.service.create_guest(
                CreateGuestDTO(
                    name="Rohan Sharma",
                    pancard_number="ABCDE1234F",
                    team_lead_id=self.team_lead.id,
                    package_id="PKG-HIM-001",
                    phone_number="9876543210",
                    alternate_phone_number="9876543210",
                )
            )

    def test_unknown_team_lead_raises_not_found(self):
        with self.assertRaises(NotFoundError):
            self.service.create_guest(
                CreateGuestDTO(
                    name="Rohan Sharma",
                    pancard_number="ABCDE1234F",
                    team_lead_id=999,
                    package_id="PKG-HIM-001",
                    phone_number="9876543210",
                )
            )

    def test_update_status_and_attendence(self):
        guest = self.service.create_guest(
            CreateGuestDTO(
                name="Priya Verma",
                aadharcard_number="123456789012",
                pancard_number="ABCDE1234F",
                team_lead_id=self.team_lead.id,
                package_id="PKG-GOA-002",
                phone_number="9876543210",
            )
        )
        updated_status = self.service.update_status(guest.guest_id, "deactive")
        self.assertEqual(updated_status.status, "deactive")

        marked = self.service.mark_attendence(guest.guest_id, True)
        self.assertTrue(marked.attendence)
