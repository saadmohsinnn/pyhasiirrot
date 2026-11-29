"""Logic for rescheduling regular cleaning visits that fall on public holidays."""

from dataclasses import dataclass
from datetime import date, timedelta

import holidays

# A cleaner has two visits per day: morning (AP, 8.00) and afternoon (IP, 12.30).
SLOTS = ("AP", "IP")

# The monday from which weeks are counted. Any Monday works, as long as it never changes
ANCHOR_MONDAY = date(2026, 1, 5)

# Finnish public holidays, including jouluaatto ja juhannusaatto.
FINNISH_HOLIDAYS = holidays.Finland(years=[2026, 2027])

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

def days_between(start: date, end: date) -> list[date]:
    """Return everyday form start to end, both included."""
    days = []
    day = start
    while day <= end:
        days.append(day)
        day += timedelta(days=1)
    return days

def regular_visits(customers: list[Customer], start: date, end: date) -> list[Visit]:
    """Return all regular visits of the customer between start and end."""
    visits = []
    for day in days_between(start, end):
        for customer in customers:
            if has_regular_visit(customer, day):
                visits.append(Visit(customer.id, customer.cleaner_id, day, customer.slot))
    return visits

def holiday_visits(visits: list[Visit]) -> list[Visit]:
    """Return the visits that fall on a public holiday."""
    result = []
    for visit in visits:
        if visit.day in FINNISH_HOLIDAYS:
            result.append(visit)
    return result



















