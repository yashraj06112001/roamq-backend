from typing import Optional
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.exceptions import DomainError
from apps.common.http import domain_error_to_response
from apps.users.serializers import UserCreateSerializer, UserResponseSerializer
from .dependencies import get_auth_service
from .interfaces import IAuthService
from .serializers import (
    LoginSerializer,
    LogoutSerializer,
    RefreshTokenSerializer,
    TokenPairResponseSerializer,
)


class BaseAuthAPIView(APIView):
    """
    Base view for the auth app that supports constructor-level DI for IAuthService.
    All auth endpoints inherit from this so unit tests can inject a fake service
    without touching the DI container.
    """
    auth_service: Optional[IAuthService] = None

    def __init__(self, auth_service: Optional[IAuthService] = None, **kwargs):
        super().__init__(**kwargs)
        self._auth_service = auth_service

    def get_service(self) -> IAuthService:
        """Return injected service or fall back to the production DI container."""
        return self._auth_service or self.auth_service or get_auth_service()


# =============================================================================
# POST /api/auth/register/
# =============================================================================
class RegisterAPIView(BaseAuthAPIView):
    """
    Public endpoint: Create a new account and receive a JWT token pair immediately.

    Request body:
        {
          "username": "john_doe",
          "password": "mySecurePass123",
          "email": "john@example.com",    // optional
          "phone_number": "9876543210"    // optional
          ... (all other CustomUser fields)
        }

    Response 201:
        {
          "access":  "<jwt-access-token>",
          "refresh": "<jwt-refresh-token>"
        }

    Errors:
        400 - Serializer validation failed (missing fields, bad format)
        409 - Username already taken
    """
    # Anyone can register - no token required
    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        # Reuse the same UserCreateSerializer from the users app to stay DRY
        serializer = UserCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            token_pair = self.get_service().register(serializer.to_dto())
        except DomainError as exc:
            return domain_error_to_response(exc)
        return Response(
            TokenPairResponseSerializer(token_pair).data,
            status=status.HTTP_201_CREATED,
        )


# =============================================================================
# POST /api/auth/login/
# =============================================================================
class LoginAPIView(BaseAuthAPIView):
    """
    Public endpoint: Authenticate with username + password, receive JWT tokens.

    Request body:
        {"username": "john_doe", "password": "mySecurePass123"}

    Response 200:
        {
          "access":  "<jwt-access-token>",   // 60 min TTL
          "refresh": "<jwt-refresh-token>"   // 7 day TTL
        }

    Errors:
        400 - Invalid credentials or inactive account
    """
    # Login is public - no token required
    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            token_pair = self.get_service().login(serializer.to_dto())
        except DomainError as exc:
            return domain_error_to_response(exc)
        return Response(
            TokenPairResponseSerializer(token_pair).data,
            status=status.HTTP_200_OK,
        )


# =============================================================================
# POST /api/auth/refresh/
# =============================================================================
class TokenRefreshAPIView(BaseAuthAPIView):
    """
    Public endpoint: Exchange a valid refresh token for a fresh token pair.

    Why is this needed?
      Access tokens are short-lived (60 min).  Instead of asking the user to
      log in again every hour, the client silently calls this endpoint using
      the long-lived refresh token to get a new access token.

    Request body:
        {"refresh": "<your-refresh-token>"}

    Response 200:
        {
          "access":  "<new-jwt-access-token>",
          "refresh": "<new-jwt-refresh-token>"   // old refresh is now blacklisted
        }

    Errors:
        400 - Refresh token is expired, invalid, or already blacklisted
    """
    # Refresh endpoint is intentionally public (the token itself is the proof)
    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        serializer = RefreshTokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            token_pair = self.get_service().refresh_access_token(
                serializer.validated_data["refresh"]
            )
        except DomainError as exc:
            return domain_error_to_response(exc)
        return Response(
            TokenPairResponseSerializer(token_pair).data,
            status=status.HTTP_200_OK,
        )


# =============================================================================
# POST /api/auth/logout/
# =============================================================================
class LogoutAPIView(BaseAuthAPIView):
    """
    Protected endpoint: Blacklist the refresh token to fully log the user out.

    Why do we need to send the refresh token on logout?
      The access token is stateless (we cannot revoke it server-side before it
      expires).  By blacklisting the refresh token, we guarantee the attacker
      cannot use it to mint new access tokens even if they stole it.
      The current access token will expire naturally within 60 minutes.

    Request body:
        {"refresh": "<your-refresh-token>"}

    Response 204 No Content (empty body on success)

    Errors:
        400 - Refresh token is already invalid or blacklisted
        401 - No valid access token in Authorization header
    """
    # Must be logged in with a valid access token to call logout
    permission_classes = [IsAuthenticated]

    def post(self, request: Request) -> Response:
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            self.get_service().logout(serializer.validated_data["refresh"])
        except DomainError as exc:
            return domain_error_to_response(exc)
        return Response(status=status.HTTP_204_NO_CONTENT)


# =============================================================================
# GET /api/auth/me/
# =============================================================================
class MeAPIView(BaseAuthAPIView):
    """
    Protected endpoint: Return the profile of the currently logged-in user.

    How it works:
      1. Client sends request with header:  Authorization: Bearer <access-token>
      2. DRF's JWTAuthentication middleware decodes the token, reads user_id
         from the payload, fetches the CustomUser row, and sets request.user.
      3. This view just serialises request.user and returns it.

    Response 200:
        {
          "id": 1,
          "username": "john_doe",
          "email": "john@example.com",
          "phone_number": "9876543210",
          ...
        }

    Errors:
        401 - Missing or expired access token
    """
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        # request.user is already resolved by JWTAuthentication middleware
        user = self.get_service().get_authenticated_user(request.user)
        return Response(
            UserResponseSerializer(user).data,
            status=status.HTTP_200_OK,
        )
