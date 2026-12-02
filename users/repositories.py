from typing import Iterable, Optional
from .dtos import CreateUserDTO, UpdateUserDTO
from .interfaces import IUserRepository
from .models import CustomUser


class DjangoUserRepository(IUserRepository):
    """Django ORM implementation of IUserRepository."""

    def get_by_id(self, user_id: int) -> Optional[CustomUser]:
        return CustomUser.objects.filter(id=user_id).first()

    def get_by_username(self, username: str) -> Optional[CustomUser]:
        return CustomUser.objects.filter(username=username).first()

    def list_all(self, role_filter: Optional[str] = None) -> Iterable[CustomUser]:
        """Return all users, optionally narrowed to a specific role."""
        qs = CustomUser.objects.all().order_by("id")
        if role_filter:
            qs = qs.filter(role=role_filter)
        return qs

    def exists_by_unique_field(
        self, field_name: str, value: str, exclude_user_id: Optional[int] = None
    ) -> bool:
        qs = CustomUser.objects.filter(**{field_name: value})
        if exclude_user_id is not None:
            qs = qs.exclude(id=exclude_user_id)
        return qs.exists()

    def create(self, dto: CreateUserDTO) -> CustomUser:
        return CustomUser.objects.create_user(
            username=dto.username,
            password=dto.password,
            email=dto.email or "",
            first_name=dto.first_name or "",
            last_name=dto.last_name or "",
            phone_number=dto.phone_number,
            aadhar_number=dto.aadhar_number,
            passport_number=dto.passport_number,
            city=dto.city,
            country=dto.country,
            first_line_address=dto.first_line_address,
            second_line_address=dto.second_line_address,
            gender=dto.gender,
            # Role is explicitly stored; defaults to 'user' at DTO level
            role=dto.role,
        )

    def update(self, user: CustomUser, dto: UpdateUserDTO) -> CustomUser:
        updatable_fields = (
            "email",
            "first_name",
            "last_name",
            "phone_number",
            "aadhar_number",
            "passport_number",
            "city",
            "country",
            "first_line_address",
            "second_line_address",
            "gender",
        )
        for field in updatable_fields:
            value = getattr(dto, field)
            if value is not None:
                setattr(user, field, value)
        user.save()
        return user

    def save(self, user: CustomUser) -> CustomUser:
        user.save()
        return user

    def delete(self, user: CustomUser) -> None:
        user.delete()
