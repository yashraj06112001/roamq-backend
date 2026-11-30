from dataclasses import dataclass


@dataclass(frozen=True)
class LoginDTO:
    """
    Immutable transfer object carrying credentials for a login attempt.
    Passed from the view -> auth service so the service stays
    decoupled from HTTP request objects.
    """
    username: str
    password: str


@dataclass(frozen=True)
class TokenPairDTO:
    """
    Immutable transfer object carrying the JWT access + refresh token pair
    that is returned to the client after a successful login or registration.
    """
    access: str    # Short-lived JWT (default 60 min).  Used for every API call.
    refresh: str   # Long-lived JWT (default 7 days).  Used ONLY to get a new access token.
