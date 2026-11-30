from django.test import SimpleTestCase
from unittest.mock import MagicMock
from apps.common.exceptions import ValidationError as DomainValidationError
from apps.users.dtos import CreateUserDTO
from .dtos import LoginDTO, TokenPairDTO
from .interfaces import IAuthService
from .services import JWTAuthService


class FakeUserService:
    """Minimal fake IUserService for auth service unit tests."""

    def __init__(self):
        self._users = {}
        self._next_id = 1

    def create_user(self, dto: CreateUserDTO):
        from apps.users.models import CustomUser
        user = MagicMock(spec=CustomUser)
        user.id = self._next_id
        user.username = dto.username
        user.is_active = True
        self._users[dto.username] = user
        self._next_id += 1
        return user


class FakeAuthService(IAuthService):
    """
    In-memory fake implementation of IAuthService for unit testing views
    without hitting Django's ORM or SimpleJWT's crypto operations.
    """
    FAKE_ACCESS = "fake.access.token"
    FAKE_REFRESH = "fake.refresh.token"

    def register(self, dto: CreateUserDTO) -> TokenPairDTO:
        return TokenPairDTO(access=self.FAKE_ACCESS, refresh=self.FAKE_REFRESH)

    def login(self, dto: LoginDTO) -> TokenPairDTO:
        if dto.username == "wrong" or dto.password == "wrong":
            raise DomainValidationError("Invalid credentials.")
        return TokenPairDTO(access=self.FAKE_ACCESS, refresh=self.FAKE_REFRESH)

    def refresh_access_token(self, refresh_token: str) -> TokenPairDTO:
        if refresh_token == "expired":
            raise DomainValidationError("Token is invalid or expired.")
        return TokenPairDTO(access=self.FAKE_ACCESS, refresh=self.FAKE_REFRESH)

    def logout(self, refresh_token: str) -> None:
        if refresh_token == "bad":
            raise DomainValidationError("Token is already blacklisted.")

    def get_authenticated_user(self, user):
        return user


class AuthServiceLogicTest(SimpleTestCase):
    """Unit tests for FakeAuthService covering basic contract behaviour."""

    def setUp(self):
        self.service = FakeAuthService()

    def test_login_returns_token_pair(self):
        pair = self.service.login(LoginDTO(username="alice", password="pass123"))
        self.assertEqual(pair.access, FakeAuthService.FAKE_ACCESS)
        self.assertEqual(pair.refresh, FakeAuthService.FAKE_REFRESH)

    def test_login_with_wrong_credentials_raises_validation_error(self):
        with self.assertRaises(DomainValidationError):
            self.service.login(LoginDTO(username="wrong", password="wrong"))

    def test_refresh_with_expired_token_raises_validation_error(self):
        with self.assertRaises(DomainValidationError):
            self.service.refresh_access_token("expired")

    def test_logout_with_bad_token_raises_validation_error(self):
        with self.assertRaises(DomainValidationError):
            self.service.logout("bad")

    def test_register_returns_token_pair(self):
        pair = self.service.register(
            CreateUserDTO(username="bob", password="securepass")
        )
        self.assertEqual(pair.access, FakeAuthService.FAKE_ACCESS)
