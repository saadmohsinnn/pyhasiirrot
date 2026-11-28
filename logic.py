"""Logic for rescheduling regular cleaning visits that fall on public holidays."""

from dataclasses import dataclass
from datetime import date

# A cleaner has two visits per day: morning (AP, 8.00) and afternoon (IP, 12.30).
SLOTS = ("AP", "IP")

# The monday from which weeks are counted. Any Monday works, as long as it never changes
ANCHOR_MONDAY = date(2026, 1, 5)

# How many weeks one cycle lasts for each visit frequency (visits per month).
CYCLE_WEEKS = {4: 1, 2: 2, 1: 4}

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

def week_number(day: date) -> int:
    """Return how many weeks have passed since ANCHOR_MONDAY."""
    return (day - ANCHOR_MONDAY).days // 7

def has_regular_visit(customer: Customer, day: date) -> bool:
    """Return true if the customer regular visit falls on the given day."""
    if day.weekday() != customer.weekday:
     return False
    cycle = CYCLE_WEEKS[customer.visits_per_month]
    return week_number(day) % cycle == customer.week_offset