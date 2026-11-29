from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class CreateUserDTO:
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


@dataclass(frozen=True)
class UpdateUserDTO:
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
