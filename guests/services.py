from typing import Iterable, Optional
from apps.common.exceptions import NotFoundError, ValidationError
from apps.users.interfaces import IUserRepository
from .dtos import CreateGuestDTO, UpdateGuestDTO
from .interfaces import IGuestRepository, IGuestService
from .models import Guest


class GuestService(IGuestService):
    """Business logic for guest management with injected repositories."""

    VALID_STATUSES = {choice[0] for choice in Guest.STATUS_CHOICES}

    def __init__(
        self,
        guest_repository: IGuestRepository,
        user_repository: IUserRepository,
    ):
        # Inject repository interfaces so business logic stays decoupled from ORM
        self._guest_repo = guest_repository
        self._user_repo = user_repository

    @staticmethod
    def _validate_identity_documents(
        aadharcard_number: Optional[str],
        pancard_number: Optional[str],
    ) -> None:
        """Ensure at least one of Aadhar or PAN card number is provided."""
        has_aadhar = bool(aadharcard_number and aadharcard_number.strip())
        has_pan = bool(pancard_number and pancard_number.strip())
        if not has_aadhar and not has_pan:
            raise ValidationError(
                "At least one of aadharcard_number or pancard_number is required."
            )

    @staticmethod
    def _validate_phone_numbers(
        phone_number: str,
        alternate_phone_number: Optional[str],
    ) -> None:
        """Ensure alternate phone number is not identical to primary phone number."""
        if alternate_phone_number and alternate_phone_number == phone_number:
            raise ValidationError(
                "alternate_phone_number cannot be the same as phone_number."
            )

    def _validate_status(self, status_value: str) -> None:
        """Ensure status is either 'active' or 'deactive'."""
        if status_value not in self.VALID_STATUSES:
            raise ValidationError(
                f"Invalid status '{status_value}'. Must be one of {sorted(self.VALID_STATUSES)}."
            )

    def create_guest(self, dto: CreateGuestDTO) -> Guest:
        if not dto.name or not dto.name.strip():
            raise ValidationError("Guest name is required.")
        if not dto.package_id or not dto.package_id.strip():
            raise ValidationError("package_id is required.")

        self._validate_identity_documents(dto.aadharcard_number, dto.pancard_number)
        self._validate_phone_numbers(dto.phone_number, dto.alternate_phone_number)
        self._validate_status(dto.status)

        # Verify the referenced team_lead exists in the users table
        team_lead = self._user_repo.get_by_id(dto.team_lead_id)
        if team_lead is None:
            raise NotFoundError(f"Team lead user with id {dto.team_lead_id} not found.")

        return self._guest_repo.create(team_lead=team_lead, dto=dto)

    def get_guest(self, guest_id: int) -> Guest:
        guest = self._guest_repo.get_by_id(guest_id)
        if guest is None:
            raise NotFoundError(f"Guest with guest_id {guest_id} not found.")
        return guest

    def list_guests(
        self,
        team_lead_id: Optional[int] = None,
        package_id: Optional[str] = None,
        status_filter: Optional[str] = None,
        attendence: Optional[bool] = None,
    ) -> Iterable[Guest]:
        if status_filter is not None:
            self._validate_status(status_filter)
        return self._guest_repo.list_guests(
            team_lead_id=team_lead_id,
            package_id=package_id,
            status_filter=status_filter,
            attendence=attendence,
        )

    def update_guest(self, guest_id: int, dto: UpdateGuestDTO) -> Guest:
        guest = self.get_guest(guest_id)

        if dto.name is not None and not dto.name.strip():
            raise ValidationError("Guest name cannot be blank.")
        if dto.package_id is not None and not dto.package_id.strip():
            raise ValidationError("package_id cannot be blank.")
        if dto.status is not None:
            self._validate_status(dto.status)

        # Resolve team_lead if reassignment was requested
        new_team_lead = None
        if dto.team_lead_id is not None:
            new_team_lead = self._user_repo.get_by_id(dto.team_lead_id)
            if new_team_lead is None:
                raise NotFoundError(
                    f"Team lead user with id {dto.team_lead_id} not found."
                )

        # Validate resulting identity document and phone invariants after merging updates
        effective_aadhar = (
            dto.aadharcard_number
            if dto.aadharcard_number is not None
            else guest.aadharcard_number
        )
        effective_pan = (
            dto.pancard_number
            if dto.pancard_number is not None
            else guest.pancard_number
        )
        self._validate_identity_documents(effective_aadhar, effective_pan)

        effective_phone = (
            dto.phone_number if dto.phone_number is not None else guest.phone_number
        )
        effective_alt_phone = (
            dto.alternate_phone_number
            if dto.alternate_phone_number is not None
            else guest.alternate_phone_number
        )
        self._validate_phone_numbers(effective_phone, effective_alt_phone)

        return self._guest_repo.update(guest=guest, dto=dto, team_lead=new_team_lead)

    def update_status(self, guest_id: int, new_status: str) -> Guest:
        self._validate_status(new_status)
        guest = self.get_guest(guest_id)
        guest.status = new_status
        return self._guest_repo.save(guest, update_fields=["status", "updated_at"])

    def mark_attendence(self, guest_id: int, attendence: bool) -> Guest:
        guest = self.get_guest(guest_id)
        guest.attendence = attendence
        return self._guest_repo.save(guest, update_fields=["attendence", "updated_at"])

    def delete_guest(self, guest_id: int) -> None:
        guest = self.get_guest(guest_id)
        self._guest_repo.delete(guest)
