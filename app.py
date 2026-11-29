"""Streamlit user interface for the holiday rescheduling demo."""

from datetime import date

import streamlit as st

from demodata import CLEANERS, CUSTOMERS
from logic import plan_moves

WEEKDAYS = ["ma", "ti", "ke", "to", "pe", "la", "su"]
SLOT_TIMES = {"AP": "klo 8.00", "IP": "klo 12.30"}

CUSTOMERS_BY_ID = {}
for customer in CUSTOMERS:
    CUSTOMERS_BY_ID[customer.id] = customer

CLEANER_NAMES = {}
for cleaner in CLEANERS:
    CLEANER_NAMES[cleaner.id] = cleaner.name


def show_time(day: date, slot: str) -> str:
    """Return a visit time in Finnish, for example 'to 24.12.2026 klo 8.00'."""
    return f"{WEEKDAYS[day.weekday()]} {day.day}.{day.month}.{day.year} {SLOT_TIMES[slot]}"


st.set_page_config(page_title="Pyhäsiirrot", layout="wide")
st.title("Pyhäpäivien siirtosuunnittelija")
st.write("Kun vakiokäynti osuu pyhäpäivälle, demo ehdottaa sille uuden ajan. "
         "Jos vapaata aikaa ei löydy, se laskee asiakkaalle hyvityksen.")
st.caption("Kaikki tiedot ovat kuvitteellisia: 6 siivoojaa ja 92 vakioasiakasta.")

start = st.date_input("Jakson alku", date(2026, 12, 21), format="DD.MM.YYYY")
end = st.date_input("Jakson loppu", date(2027, 1, 8), format="DD.MM.YYYY")

if st.button("Laske siirtoehdotukset", type="primary"):
    proposals, booked = plan_moves(CUSTOMERS, CLEANERS, start, end)
    st.session_state["proposals"] = proposals
    st.session_state["booked"] = booked

if "proposals" in st.session_state:
    proposals = st.session_state["proposals"]
    moved = 0
    same_cleaner = 0
    refunds = 0.0
    rows = []
    for proposal in proposals:
        visit = proposal.visit
        customer = CUSTOMERS_BY_ID[visit.customer_id]
        if proposal.new_slot is None:
            new_time = "ei vapaata aikaa"
            new_cleaner = ""
            refunds += proposal.refund
        else:
            cleaner_id, day, slot = proposal.new_slot
            new_time = show_time(day, slot)
            new_cleaner = CLEANER_NAMES[cleaner_id]
            moved += 1
            if cleaner_id == visit.cleaner_id:
                same_cleaner += 1
        rows.append({
            "Asiakas": f"{customer.name} ({customer.visits_per_month}×/kk)",
            "Pyhälle osuva käynti": show_time(visit.day, visit.slot),
            "Vakiosiivooja": CLEANER_NAMES[visit.cleaner_id],
            "Uusi aika": new_time,
            "Uusi siivooja": new_cleaner,
            "Hyvitys €": proposal.refund,
        })

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Pyhille osuvat käynnit", len(proposals))
    col2.metric("Siirretty", moved)
    col3.metric("Sama siivooja säilyi", f"{same_cleaner} / {moved}")
    col4.metric("Hyvitykset yhteensä", f"{refunds:.2f} €")
    st.dataframe(rows, width="stretch", hide_index=True)