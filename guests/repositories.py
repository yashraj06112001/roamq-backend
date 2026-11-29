from typing import Iterable, Optional
from apps.users.models import CustomUser
from .dtos import CreateGuestDTO, UpdateGuestDTO
from .interfaces import IGuestRepository
from .models import Guest


class DjangoGuestRepository(IGuestRepository):
    """Django ORM implementation of IGuestRepository."""

    def get_by_id(self, guest_id: int) -> Optional[Guest]:
        # Eager-load team_lead to avoid N+1 queries when serializing
        return Guest.objects.select_related("team_lead").filter(guest_id=guest_id).first()

    def list_guests(
        self,
        team_lead_id: Optional[int] = None,
        package_id: Optional[str] = None,
        status_filter: Optional[str] = None,
        attendence: Optional[bool] = None,
    ) -> Iterable[Guest]:
        qs = Guest.objects.select_related("team_lead").all()
        if team_lead_id is not None:
            qs = qs.filter(team_lead_id=team_lead_id)
        if package_id:
            qs = qs.filter(package_id=package_id)
        if status_filter:
            qs = qs.filter(status=status_filter)
        if attendence is not None:
            qs = qs.filter(attendence=attendence)
        return qs

    def create(self, team_lead: CustomUser, dto: CreateGuestDTO) -> Guest:
        return Guest.objects.create(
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

    def update(
        self,
        guest: Guest,
        dto: UpdateGuestDTO,
        team_lead: Optional[CustomUser] = None,
    ) -> Guest:
        # Update team_lead only when a new team_lead instance was resolved
        if team_lead is not None:
            guest.team_lead = team_lead

        updatable_fields = (
            "name",
            "aadharcard_number",
            "pancard_number",
            "package_id",
            "phone_number",
            "alternate_phone_number",
            "status",
            "attendence",
        )
        for field in updatable_fields:
            value = getattr(dto, field)
            if value is not None:
                setattr(guest, field, value)

        guest.save()
        return guest

    def save(self, guest: Guest, update_fields: Optional[list[str]] = None) -> Guest:
        guest.save(update_fields=update_fields)
        return guest

    def delete(self, guest: Guest) -> None:
        guest.delete()
