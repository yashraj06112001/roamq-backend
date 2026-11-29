from typing import Iterable, Optional
from django.test import SimpleTestCase
from apps.common.exceptions import ConflictError, NotFoundError, ValidationError
from .dtos import CreateUserDTO, UpdateUserDTO
from .interfaces import IUserRepository
from .models import CustomUser
from .services import UserService


class InMemoryUserRepository(IUserRepository):
    """Fake repository for unit-testing UserService in isolation via DI."""

    def __init__(self):
        self._users: dict[int, CustomUser] = {}
        self._next_id = 1

    def get_by_id(self, user_id: int) -> Optional[CustomUser]:
        return self._users.get(user_id)

    def get_by_username(self, username: str) -> Optional[CustomUser]:
        return next((u for u in self._users.values() if u.username == username), None)

    def list_all(self) -> Iterable[CustomUser]:
        return list(self._users.values())

    def exists_by_unique_field(
        self, field_name: str, value: str, exclude_user_id: Optional[int] = None
    ) -> bool:
        return any(
            getattr(u, field_name) == value and u.id != exclude_user_id
            for u in self._users.values()
        )

    def create(self, dto: CreateUserDTO) -> CustomUser:
        user = CustomUser(
            id=self._next_id,
            username=dto.username,
            email=dto.email or "",
            phone_number=dto.phone_number,
            aadhar_number=dto.aadhar_number,
            passport_number=dto.passport_number,
            city=dto.city,
            country=dto.country,
            credits=0,
        )
        self._users[self._next_id] = user
        self._next_id += 1
        return user

    def update(self, user: CustomUser, dto: UpdateUserDTO) -> CustomUser:
        for field in (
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
        ):
            val = getattr(dto, field)
            if val is not None:
                setattr(user, field, val)
        return user

    def save(self, user: CustomUser) -> CustomUser:
        self._users[user.id] = user
        return user

    def delete(self, user: CustomUser) -> None:
        self._users.pop(user.id, None)


class UserServiceTest(SimpleTestCase):
    def setUp(self):
        self.repo = InMemoryUserRepository()
        self.service = UserService(user_repository=self.repo)

    def test_create_and_get_user(self):
        user = self.service.create_user(
            CreateUserDTO(username="alice", password="strongpassword", phone_number="9876543210")
        )
        fetched = self.service.get_user(user.id)
        self.assertEqual(fetched.username, "alice")

    def test_duplicate_username_raises_conflict(self):
        self.service.create_user(CreateUserDTO(username="alice", password="strongpassword"))
        with self.assertRaises(ConflictError):
            self.service.create_user(CreateUserDTO(username="alice", password="strongpassword"))

    def test_add_credits_validates_positive_amount(self):
        user = self.service.create_user(CreateUserDTO(username="bob", password="strongpassword"))
        updated = self.service.add_credits(user.id, 50)
        self.assertEqual(updated.credits, 50)
        with self.assertRaises(ValidationError):
            self.service.add_credits(user.id, 0)

    def test_get_missing_user_raises_not_found(self):
        with self.assertRaises(NotFoundError):
            self.service.get_user(999)
