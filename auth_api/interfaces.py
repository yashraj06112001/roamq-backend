from abc import ABC, abstractmethod
from apps.users.dtos import CreateUserDTO
from apps.users.models import CustomUser
from .dtos import LoginDTO, TokenPairDTO


class IAuthService(ABC):
    """
    Business-logic contract for JWT authentication operations.
    Decouples views from the concrete implementation so the service can be
    swapped or mocked in tests without touching view code.
    """

    @abstractmethod
    def register(self, dto: CreateUserDTO) -> TokenPairDTO:
        """
        Create a new CustomUser account and immediately return a JWT token pair.
        Raises ConflictError if the username already exists.
        Raises ValidationError if the password is too weak or fields are invalid.
        """

    @abstractmethod
    def login(self, dto: LoginDTO) -> TokenPairDTO:
        """
        Validate credentials and return a JWT token pair.
        Raises ValidationError if credentials are wrong or the account is inactive.
        """

    @abstractmethod
    def refresh_access_token(self, refresh_token: str) -> TokenPairDTO:
        """
        Validate a refresh token, blacklist it (rotation), and return a fresh token pair.
        Raises ValidationError if the refresh token is expired, invalid, or already blacklisted.
        """

    @abstractmethod
    def logout(self, refresh_token: str) -> None:
        """
        Blacklist the given refresh token so it can never be used again.
        Raises ValidationError if the token is already invalid.
        """

    @abstractmethod
    def get_authenticated_user(self, user: CustomUser) -> CustomUser:
        """
        Return the currently authenticated user object (for the /me endpoint).
        The user is already resolved from the JWT by DRF's JWTAuthentication
        middleware and placed on request.user.
        """
