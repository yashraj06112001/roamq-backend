from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from apps.common.exceptions import ValidationError as DomainValidationError
from apps.users.dtos import CreateUserDTO
from apps.users.interfaces import IUserService
from apps.users.models import CustomUser
from .dtos import LoginDTO, TokenPairDTO
from .interfaces import IAuthService


class JWTAuthService(IAuthService):
    """
    Concrete implementation of IAuthService using SimpleJWT for token management
    and IUserService for user creation / retrieval.

    Dependency Injection:
        user_service: IUserService  - injected so we can create/fetch users without
                                      coupling to the ORM directly.
    """

    def __init__(self, user_service: IUserService):
        # Inject user service so business logic stays decoupled from the ORM
        self._user_service = user_service

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _generate_token_pair_for_user(user: CustomUser) -> TokenPairDTO:
        """
        Use SimpleJWT's RefreshToken to generate a brand-new token pair for a user.
        RefreshToken.for_user() embeds user_id in the JWT payload and signs it
        with settings.SECRET_KEY using the HS256 algorithm.
        """
        refresh = RefreshToken.for_user(user)
        return TokenPairDTO(
            access=str(refresh.access_token),
            refresh=str(refresh),
        )

    # ------------------------------------------------------------------
    # IAuthService implementation
    # ------------------------------------------------------------------

    def register(self, dto: CreateUserDTO) -> TokenPairDTO:
        """
        Create a new user via IUserService (which enforces all uniqueness/domain rules)
        then immediately issue a JWT pair so the client is logged in straight away.
        """
        # Delegate user creation to UserService (handles ConflictError / ValidationError)
        user = self._user_service.create_user(dto)
        # Issue tokens for the freshly created user
        return self._generate_token_pair_for_user(user)

    def login(self, dto: LoginDTO) -> TokenPairDTO:
        """
        Authenticate using Django's built-in check_password machinery.
        We fetch by username via IUserRepository (through IUserService.get_user)
        and manually verify the password to stay decoupled from request objects.
        """
        from django.contrib.auth import authenticate

        # Django's authenticate() runs check_password + is_active checks
        user = authenticate(username=dto.username, password=dto.password)
        if user is None:
            raise DomainValidationError(
                "Invalid credentials. Please check your username and password."
            )
        if not user.is_active:
            raise DomainValidationError(
                "This account has been deactivated. Please contact support."
            )
        return self._generate_token_pair_for_user(user)

    def refresh_access_token(self, refresh_token: str) -> TokenPairDTO:
        """
        Validate the submitted refresh token using SimpleJWT.
        Because ROTATE_REFRESH_TOKENS=True and BLACKLIST_AFTER_ROTATION=True in
        settings, SimpleJWT automatically blacklists the old refresh token
        and issues a brand-new one.  We just wrap any TokenError into a
        domain ValidationError so the view layer stays clean.
        """
        try:
            token = RefreshToken(refresh_token)
            # Access token is derived from the refresh token
            new_access = str(token.access_token)

            # Trigger rotation: blacklist old refresh token and generate new one
            token.blacklist()
            new_refresh_token = RefreshToken.for_user(
                CustomUser.objects.get(id=token["user_id"])
            )
            return TokenPairDTO(
                access=str(new_refresh_token.access_token),
                refresh=str(new_refresh_token),
            )
        except TokenError as exc:
            raise DomainValidationError(str(exc))

    def logout(self, refresh_token: str) -> None:
        """
        Blacklist the refresh token so the user is fully logged out.
        Even if the access token hasn't expired yet, it cannot be refreshed,
        so it effectively becomes useless after its short TTL.
        """
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
        except TokenError as exc:
            raise DomainValidationError(str(exc))

    def get_authenticated_user(self, user: CustomUser) -> CustomUser:
        """
        Simply return the user that was already resolved by DRF's
        JWTAuthentication middleware and attached to request.user.
        No DB lookup needed—the JWT payload already contains user_id which
        DRF resolved to a full model instance for us.
        """
        return user
