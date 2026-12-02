from dataclasses import dataclass
from typing import Optional
from .models import CustomUser


@dataclass(frozen=True)
class CreateUserDTO:
    """
    Immutable transfer object for creating a new CustomUser.
    The role field defaults to 'user' (least privileged).
    Only a superadmin can supply role='admin' or role='superadmin'
    — that check lives in UserService, not here.
    """
    username: str
    password: str
    email: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone_number: Optional[str] = None
    aadhar_number: Optional[str] = None
    passport_number: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    first_line_address: Optional[str] = None
    second_line_address: Optional[str] = None
    gender: Optional[str] = None
    # Role defaults to the least privileged; elevated roles require superadmin caller
    role: str = CustomUser.ROLE_USER


@dataclass(frozen=True)
class UpdateUserDTO:
    """
    Immutable transfer object for partially updating a CustomUser.
    All fields are Optional – only non-None values are applied.
    Role changes go through a dedicated change_role service method
    so access control can be enforced separately.
    """
    email: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone_number: Optional[str] = None
    aadhar_number: Optional[str] = None
    passport_number: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    first_line_address: Optional[str] = None
    second_line_address: Optional[str] = None
    gender: Optional[str] = None
