from rest_framework import serializers
from apps.users.serializers import UserCreateSerializer, UserResponseSerializer
from .dtos import LoginDTO, TokenPairDTO


class LoginSerializer(serializers.Serializer):
    """
    Validates login request payloads.
    Only username + password required; write_only=True ensures password
    is never echoed back in any response.
    """
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True)

    def to_dto(self) -> LoginDTO:
        """Convert validated data into an immutable LoginDTO."""
        return LoginDTO(
            username=self.validated_data["username"],
            password=self.validated_data["password"],
        )


class TokenPairResponseSerializer(serializers.Serializer):
    """
    Serializes the JWT token pair response returned to the client.
    Both tokens are returned on login/register/refresh.

    Client responsibilities:
      - access  -> store in memory (or short-lived storage). Send in every
                   API request header:  Authorization: Bearer <access>
      - refresh -> store securely (HTTP-only cookie recommended).
                   Send ONLY to POST /api/auth/refresh/ when access expires.
    """
    access = serializers.CharField(read_only=True)
    refresh = serializers.CharField(read_only=True)


class RefreshTokenSerializer(serializers.Serializer):
    """
    Validates token-refresh request payloads.
    Client must send the refresh token obtained at login/register.
    """
    refresh = serializers.CharField()


class LogoutSerializer(serializers.Serializer):
    """
    Validates logout request payloads.
    Client must send the refresh token so it can be blacklisted server-side.
    Without this, the refresh token would remain valid until its natural expiry.
    """
    refresh = serializers.CharField()
