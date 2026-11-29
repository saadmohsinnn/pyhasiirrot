from datetime import date
from logic import Customer, has_regular_visit, holiday_visits, move_window, next_regular_visit, regular_visits

def make_customer(visits_per_month, week_offset, weekday=3):
    return Customer("K01", "Koti 01", "Espoo",  "S1", weekday, "AP", visits_per_month, week_offset, 290.0)

def test_biweekly_customer_alternates_over_new_year():
    customer = make_customer(2, 0)
    assert has_regular_visit(customer, date(2026, 12, 24))
    assert not has_regular_visit(customer, date(2026, 12, 31))
    assert has_regular_visit(customer, date(2027, 1, 7))

def test_monthly_customer_visits_every_fourth_week():
    customer = make_customer(1, 2)
    assert has_regular_visit(customer, date(2026, 12, 24))
    assert not has_regular_visit(customer, date(2026, 12, 31))
    assert not has_regular_visit(customer, date(2027, 1, 7))
    assert not has_regular_visit(customer, date(2027, 1, 14))
    assert has_regular_visit(customer, date(2027, 1, 21))

def test_no_visit_on_wrong_weekday():
    customer = make_customer(4, 0)
    assert not has_regular_visit(customer, date(2026, 12, 23))

def test_holiday_visits_finds_christmas_eve():
    customer = make_customer(4, 0)
    visits = regular_visits([customer], date(2026, 12, 21), date(2026, 12, 31))
    on_holidays = holiday_visits(visits)
    assert len(visits) == 2
    assert len(on_holidays) == 1
    assert on_holidays[0].day == date(2026, 12, 24)

def test_next_regular_visit_skips_holiday():
    customer = make_customer(4, 0, weekday=4)
    assert next_regular_visit(customer, date(2026, 12, 25)) == date(2027, 1, 8)

def test_move_window_has_only_working_days_before_next_visit():
    customer = make_customer(4, 0)
    window = move_window(customer, date(2026, 12, 24))
    assert window[0] == date(2026, 12, 18)
    assert window[-1] == date(2026, 12, 30)
    assert date(2026, 12, 25) not in window
    assert len (window) == 7
