"""Fictional demo data for the holiday rescheduling demo. No real people, customers or addresses."""

from datetime import date

from logic import SLOTS, Cleaner, Customer, days_between

CLEANERS = [
    Cleaner("S1", "Aino", "Helsinki"),
    Cleaner("S2", "Eetu", "Helsinki"),
    Cleaner("S3", "Helmi", "Espoo", frozenset(days_between(date(2026, 12, 28), date(2027, 1, 1)))),
    Cleaner("S4", "Juho", "Espoo"),
    Cleaner("S5", "Laura", "Vantaa"),
    Cleaner("S6", "Mikael", "Vantaa", frozenset(days_between(date(2026, 12, 21), date(2026, 12, 23)))),
]

# Fictional monthly prices by visits per month.
PRICES = {4: 520.0, 2: 290.0, 1: 165.0}

# Each cleaner's week as ten cells: Mon AP, Mon IP, Tue AP, Tue IP ... Fri IP.
# W = weekly customer, B = every other week, M = once a month, - = free week.
# The position of a letter in the cell is the customer's week_offset.
WEEK_PATTERNS = {
    "S1": ["W", "BB", "MMMM", "W", "B-", "W", "MMM-", "BB", "W", "B-"],
    "S2": ["BB", "W", "W", "MMMM", "BB", "B-", "W", "-", "MMMM", "-"],
    "S3": ["W", "W", "BB", "MMM-", "W", "BB", "B-", "W", "BB", "-"],
    "S4": ["MMMM", "BB", "W", "-", "-", "W", "BB", "MMMM", "W", "B-"],
    "S5": ["W", "B-", "BB", "W", "MMMM", "-", "W", "BB", "-", "W"],
    "S6": ["BB", "W", "MMMM", "B-", "W", "-", "BB", "B-", "W", "MMM-"],
}

VISITS_PER_MONTH = {"W": 4, "B": 2, "M": 1}


def build_customers() -> list[Customer]:
    """Create the regular customers from the week patterns."""
    customers = []
    for cleaner in CLEANERS:
        for cell_number, cell in enumerate(WEEK_PATTERNS[cleaner.id]):
            weekday = cell_number // 2
            slot = SLOTS[cell_number % 2]
            for week_offset, mark in enumerate(cell):
                if mark == "-":
                    continue
                visits_per_month = VISITS_PER_MONTH[mark]
                number = len(customers) + 1
                customers.append(Customer(f"K{number:02d}", f"Koti {number:02d}", cleaner.area, cleaner.id, weekday,
                                          slot, visits_per_month, week_offset, PRICES[visits_per_month]))
    return customers


CUSTOMERS = build_customers()