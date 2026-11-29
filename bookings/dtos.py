from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Optional


@dataclass(frozen=True)
class CreateBookingDTO:
    username: str
    package: str
    travel_date: Optional[date] = None
    number_of_travelers: int = 1
    total_price: Decimal = Decimal("0.00")
    notes: Optional[str] = None


@dataclass(frozen=True)
class UpdateBookingDTO:
    package: Optional[str] = None
    travel_date: Optional[date] = None
    number_of_travelers: Optional[int] = None
    total_price: Optional[Decimal] = None
    notes: Optional[str] = None
