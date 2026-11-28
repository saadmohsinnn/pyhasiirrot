"""Logic for rescheduling regular cleaning visits that fall on public holidays."""

from dataclasses import dataclass
from datetime import date

# A cleaner has two visits per day: morning (AP, 8.00) and afternoon (IP, 12.30).
SLOTS = ("AP", "IP")

@dataclass(frozen=True)
class Cleaner:
    id: str
    name: str
    area: str
    vacation: frozenset[date] = frozenset()

@dataclass(frozen=True)
class Customer:
    id: str
    name: str
    area: str
    cleaner_id: str
    weekday:int
    slot: str
    visits_per_month: int
    week_offset: int
    monthly_price: float

@dataclass(frozen=True)
class Visit:
    customer_id: str
    cleaner_id: str
    day: date
    slot: str
