"""Streamlit user interface for the holiday rescheduling demo."""

from datetime import date

import streamlit as st

from demodata import CLEANERS, CUSTOMERS
from logic import Customer, Proposal, handle_decline, plan_moves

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

def status_of(proposal: Proposal) -> str:
    """Return the state of a proposal as shown to the supervisor."""
    if proposal.new_slot is None:
        return "hyvitetään"
    if proposal.visit in st.session_state["accepted"]:
        return "vahvistettu"
    return "odottaa vastausta"

def message_for(proposal: Proposal, customer: Customer) -> str:
    """Return a draft message to the customer about the moved or refunded visit."""
    old_time = show_time(proposal.visit.day, proposal.visit.slot)
    if proposal.new_slot is None:
        amount = f"{proposal.refund_2.f}". replace(".", ", ")
        return (f"Hei!\n\nPyhäpäivän takia siivouksenne {old_time} ei toteudu, emmekä löytäneet sille "
                f"korvaavaa aikaa ennen seuraavaa käyntiänne. Hyvitämme käynnin osuuden {amount} € "
                f"seuraavassa laskussa.\n\nYstävällisin terveisin\nAsiakaspalvelu")
    cleaner_id, day, slot = proposal.new_slot
    if cleaner_id == proposal.visit.cleaner_id:
        cleaner_text = f"Siivoojananne on tuttu {CLEANER_NAMES[cleaner_id]}."
    else:
        cleaner_text = "Tällä kertaa siivoojana on {CLEANER_NAMES[cleaner_id]}"
    return (f"Hei!\n\nPyhäpäivän takia siivouksenne {old_time} ei toteudu. Ehdotamme uudeksi ajaksi "
            f"{show_time(day, slot)}. {cleaner_text} Sopiiko aika? Vastaattehan tähän viestiin.\n\n"
            f"Ystävällisin terveisin\nAsiakaspalvelu")


st.set_page_config(page_title="Pyhäsiirrot", layout="wide")
st.title("Pyhäpäivien siirtosuunnittelija")
st.write("Kun vakiokäynti osuu pyhäpäivälle, demo ehdottaa sille uuden ajan. "
         "Jos vapaata aikaa ei löydy, se laskee asiakkaalle hyvityksen.")
st.caption("Kaikki tiedot ovat kuvitteellisia: 6 siivoojaa ja 92 vakioasiakasta.")

with st.expander("Miten ehdotukset lasketaan"):
    st.markdown(
        "- Siivouksia tehdään arkisin, joten pyhälle osuva käynti siirretään tai hyvitetään "
        "(Kotovan sopimusehtojen kohta 3).\n"
        "- Uusi aika haetaan arkipäiviltä aikaisintaan 6 päivää ennen pyhää ja ennen asiakkaan seuraavaa "
        "vakiokäyntiä.\n"
        "- Ensin tarjotaan asiakkaan omaa siivoojaa, sitten saman alueen siivoojaa. Lähin päivä voittaa, "
        "ja tasatilanteessa aikaisempi.\n"
        "- Vapaat ajat jaetaan ensin kerran kuussa siivottaville, koska heille väliin jäävä käynti tarkoittaa "
        "kahden kuukauden taukoa.\n"
        "- Jos aikaa ei löydy, hyvitys on käynnin osuus kuukausihinnasta (kohdat 4.2 ja 6).\n"
        "- Jos asiakas hylkää ajan, se vapautetaan muille ja asiakkaalle tarjotaan seuraavaksi parasta aikaa."
    )

start = st.date_input("Jakson alku", date(2026, 12, 21), format="DD.MM.YYYY")
end = st.date_input("Jakson loppu", date(2027, 1, 8), format="DD.MM.YYYY")

if st.button("Laske siirtoehdotukset", type="primary"):
    proposals, booked = plan_moves(CUSTOMERS, CLEANERS, start, end)
    st.session_state["proposals"] = proposals
    st.session_state["booked"] = booked
    st.session_state["accepted"] = set()
    st.session_state["declined"] = {}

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
            "Tila": status_of(proposal)
        })

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Pyhille osuvat käynnit", len(proposals))
    col2.metric("Siirretty", moved)
    col3.metric("Sama siivooja säilyi", f"{same_cleaner} / {moved}")
    col4.metric("Hyvitykset yhteensä", f"{refunds:.2f} €")
    st.dataframe(rows, width="stretch", hide_index=True)

    st.subheader("Asiakkaan vastaus")
    labels = []
    for proposal in proposals:
        customer = CUSTOMERS_BY_ID[proposal.visit.customer_id]
        labels.append(f"{customer.name}, {show_time(proposal.visit.day, proposal.visit.slot)}")
    choice = st.selectbox("Valitse käynti", labels)
    index = labels.index(choice)
    proposal = proposals[index]
    customer = CUSTOMERS_BY_ID[proposal.visit.customer_id]

    st.text_area("Viestiluonnos asiakkaalle", message_for(proposal, customer), height=170)

    if status_of(proposal) == "odottaa vastausta":
        col_yes, col_no = st.columns(2)
        if col_yes.button("Asiakas hyväksyy ajan"):
            st.session_state["accepted"].add(proposal.visit)
            st.rerun()
        if col_no.button("Asiakas hylkää ajan"):
            if proposal.visit not in st.session_state["declined"]:
                st.session_state["declined"][proposal.visit] = set()
            declined = st.session_state["declined"][proposal.visit]
            proposals[index] = handle_decline(proposal, customer, CLEANERS, st.session_state["booked"], declined)
            st.rerun()
    else:
        st.info(f"Tila: {status_of(proposal)}")







