from datetime import date
from demodata import CLEANERS, CUSTOMERS
from logic import (Cleaner, Customer, Proposal, Visit, booked_slots, days_between, free_slots, handle_decline,
                   has_regular_visit, holiday_visits, move_window, next_regular_visit, plan_moves, refund,
                   regular_visits)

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

def test_booked_slots_ignore_holiday_vists():
    visits = [Visit("K01", "S1", date (2026, 12, 23), "AP"), Visit("K02", "S1", date (2026, 12, 24), "AP")]
    booked = booked_slots(visits)
    assert ("S1", date(2026, 12, 23), "AP") in booked
    assert ("S1", date(2026, 12, 24), "AP") not in booked

def test_free_slots_prefers_same_cleaner_and_nearest_day():
    customer = make_customer(4, 0)
    visit = Visit("K01", "S1", date (2026, 12, 24), "AP")
    cleaners = [Cleaner("S1", "Aino", "Espoo"), Cleaner("S2", "Eetu", "Espoo"), Cleaner("S3", "Helmi", "Vantaa")]
    booked = {("S1", date(2026, 12, 23), "AP"), ("S1", date(2026, 12, 23), "IP"), ("S1", date(2026, 12, 22), "AP")}
    options = free_slots(visit, customer, cleaners, booked)
    assert options[0] == ("S1", date (2026, 12, 22), "IP")
    for cleaner_id, day, slot in options:
        assert cleaner_id != "S3"

def test_free_slots_uses_other_cleaner_when_own_is_on_vacation():
    customer = make_customer(4, 0)
    visit = Visit("K01", "S1", date (2026, 12, 24), "AP")
    vacation = frozenset(days_between(date(2026, 12, 18), date(2026, 12, 30)))
    cleaners = [Cleaner("S1", "Aino", "Espoo", vacation), Cleaner("S2", "Eetu", "Espoo")]
    options = free_slots(visit, customer, cleaners, set ())
    assert options[0] == ("S2", date(2026, 12, 23), "AP")

def test_refund_is_one_visits_share_of_monthly_price():
    customer = make_customer(2, 0)
    assert refund(customer) == 145.0

def test_plan_moves_gives_free_slot_to_monthly_firts():
    monthly = Customer("K01", "Koti 01", "Espoo", "S1", 3, "AP", 1, 2, 165.0)
    weekly = Customer("K02", "Koti 02", "Espoo", "S1", 3, "IP", 4, 0, 520.0)
    wednesday = Customer("K03", "Koti 03", "Espoo", "S1", 2, "AP", 4, 0, 520.0)
    vacation = frozenset(days_between(date(2026, 12, 18), date(2026, 12, 22))
                         + days_between(date(2026, 12, 24), date(2026, 12, 30)))
    cleaners = [Cleaner("S1", "Aino", "Espoo", vacation)]
    proposals, booked = plan_moves([monthly, weekly, wednesday], cleaners, date(2026, 12, 24), date(2026, 12, 24))
    assert len(proposals) == 2
    assert proposals[0].visit.customer_id == "K01"
    assert proposals[0].new_slot == ("S1", date (2026, 12, 23), "IP")
    assert proposals[1].visit.customer_id == "K02"
    assert proposals[1].new_slot is None
    assert proposals[1].refund == 130.0
    assert ("S1", date(2026, 12, 23), "IP") in booked

def test_declined_time_is_released_and_next_option_offered():
    customer = make_customer(4, 0)
    visit = Visit("K01", "S1", date (2026, 12, 24), "AP")
    cleaners = [Cleaner("S1", "Aino", "Espoo")]
    proposal = Proposal(visit, ("S1", date(2026, 12, 23), "IP"), 0.0)
    booked = {("S1", date(2026, 12, 23), "AP"), ("S1", date(2026, 12, 23), "IP")}
    new_proposal = handle_decline(proposal, customer, cleaners, booked, set())
    assert new_proposal.new_slot == ("S1", date (2026, 12, 22), "AP")
    assert ("S1", date(2026, 12, 23), "IP") not in booked
    assert ("S1", date(2026, 12, 22), "AP") in booked

def test_decline_gives_refund_when_no_other_time_is_free():
    customer = make_customer(4, 0)
    visit = Visit("K01", "S1", date (2026, 12, 24), "AP")
    vacation = frozenset(days_between(date(2026, 12, 18), date(2026, 12, 22))
                         + days_between(date(2026, 12, 24), date(2026, 12, 30)))
    cleaners = [Cleaner("S1", "Aino", "Espoo", vacation)]
    proposal = Proposal(visit, ("S1", date(2026, 12, 23), "IP"), 0.0)
    booked = {("S1", date(2026, 12, 23), "AP"), ("S1", date(2026, 12, 23), "IP")}
    new_proposal = handle_decline(proposal, customer, cleaners, booked, set())
    assert new_proposal.new_slot is None
    assert new_proposal.refund == 72.5

def test_demo_plan_never_double_books_a_slot():
    proposals, booked = plan_moves(CUSTOMERS, CLEANERS, date(2026, 12, 21), date(2027, 1, 8))
    regular = booked_slots(regular_visits(CUSTOMERS, date(2026, 12, 14), date(2027, 2, 12)))
    new_slots = []
    for proposal in proposals:
        if proposal.new_slot is not None:
            assert proposal.new_slot not in regular
            new_slots.append(proposal.new_slot)
    assert len(new_slots) == len (set(new_slots))



















