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


@dataclass(frozen=True)
class Proposal:
    visit: Visit
    new_slot: tuple[str, date, str] | None
    refund: float

def week_number(day: date) -> int:
    """Return how many weeks have passed since ANCHOR_MONDAY."""
    return (day - ANCHOR_MONDAY).days // 7

def has_regular_visit(customer: Customer, day: date) -> bool:
    """Return True if the customer's regular visit falls on the given day."""
    if day.weekday() != customer.weekday:
     return False
    cycle = CYCLE_WEEKS[customer.visits_per_month]
    return week_number(day) % cycle == customer.week_offset

def days_between(start: date, end: date) -> list[date]:
    """Return every day from start to end, both included."""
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

def next_regular_visit(customer: Customer, day: date) -> date:
    """Return the customer's next regular visit after the given day that is not on a holiday."""
    next_day = day + timedelta(days=1)
    while True:
        if has_regular_visit(customer, next_day) and next_day not in FINNISH_HOLIDAYS:
            return next_day
        next_day += timedelta(days=1)

def move_window(customer: Customer, holiday: date) -> list[date]:
    """Return the working days to which a visit on a holiday can be moved."""
    first = holiday - timedelta(days=6)
    last = next_regular_visit(customer, holiday) - timedelta(days=1)
    window = []
    for day in days_between(first, last):
        if day.weekday() < 5 and day not in FINNISH_HOLIDAYS:
            window.append(day)
    return window

def booked_slots(visits: list[Visit]) -> set[tuple[str, date, str]]:
    """Return the (cleaner, day, slot) combinations that are already taken."""
    booked = set()
    for visit in visits:
        if visit.day not in FINNISH_HOLIDAYS:
            booked.add((visit.cleaner_id, visit.day, visit.slot))
    return booked

def free_slots(visit: Visit, customer: Customer, cleaners: list[Cleaner],
               booked: set[tuple[str, date, str]]) -> list[tuple[str, date, str]]:
    """Return free (cleaner, day, slot) options for a holiday visit, best option first."""
    options = []
    for day in move_window(customer, visit.day):
        for cleaner in cleaners:
            same_cleaner = cleaner.id == customer.cleaner_id
            if not same_cleaner and cleaner.area != customer.area:
                continue
            if day in cleaner.vacation:
                continue
            for slot in SLOTS:
                if (cleaner.id, day, slot) not in booked:
                    rank = (0 if same_cleaner else 1, abs((day - visit.day).days), day)
                    options.append((rank, cleaner.id, day, slot))
    options.sort()
    best_first = []
    for rank, cleaner_id, day, slot in options:
        best_first.append((cleaner_id, day, slot))
    return best_first

def refund(customer: Customer) -> float:
    """Return the refund for one cancelled visit: the visit's share of the monthly price."""
    return round(customer.monthly_price / customer.visits_per_month, 2)

def plan_moves(customers: list[Customer], cleaners: list[Cleaner], start: date,
               end: date) -> tuple[list[Proposal], set[tuple[str, date, str]]]:
    """Propose a new time for every regular visit that falls on a holiday between start and end."""
    customers_by_id = {}
    for customer in customers:
        customers_by_id[customer.id] = customer

    all_visits = regular_visits(customers, start - timedelta(days=7), end + timedelta(days=35))
    booked = booked_slots(all_visits)

    ranked = []
    for visit in holiday_visits(all_visits):
        if start <= visit.day <= end:
            customer = customers_by_id[visit.customer_id]
            rank = (customer.visits_per_month, -refund(customer), visit.day, customer.id)
            ranked.append((rank, visit))
    ranked.sort()

    proposals = []
    for rank, visit in ranked:
        customer = customers_by_id[visit.customer_id]
        options = free_slots(visit, customer, cleaners, booked)
        if options:
            best = options[0]
            booked.add(best)
            proposals.append(Proposal(visit, best, 0.0))
        else:
            proposals.append(Proposal(visit, None, refund(customer)))
    return proposals, booked

def handle_decline(proposal: Proposal, customer: Customer, cleaners: list[Cleaner],
                   booked: set[tuple[str, date, str]], declined: set[tuple[str, date, str]]) -> Proposal:
    """Return a new proposal after the customer declined the proposed time"""
    declined.add(proposal.new_slot)
    booked.discard(proposal.new_slot)
    for option in free_slots(proposal.visit, customer, cleaners, booked):
        if option not in declined:
            booked.add(option)
            return Proposal(proposal.visit, option, 0.0)
    return Proposal(proposal.visit, None, refund(customer))














