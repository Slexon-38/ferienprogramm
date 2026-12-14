
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

from dashboard.styles import apply_styles
from dashboard.components import show_event_card

# Projektverzeichnis für Imports verfügbar machen
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from core.data_loader import get_public_events



st.markdown("""
<div class="hero">
    <div class="eyebrow">
        ☀️ WIESBADEN · FERIENPROGRAMM
    </div>
    <h1>Deine Ferien. Dein Abenteuer.</h1>
    <p>
        Entdecke spannende Erlebnisse,
        kreative Workshops und jede Menge Spaß!
    </p>
</div>
""", unsafe_allow_html=True)


apply_styles()

@st.cache_data
def load_data():
    return get_public_events()


events = load_data()

st.title("☀️ Schöne Ferien – Wiesbaden")
st.write(
    "Entdecke spannende Ferienangebote, "
    "Workshops und Aktivitäten!"
)

st.info(
    "Dies ist eine Demo mit Beispieldaten "
    "aus dem Ferienprogramm Herbst 2026."
)

# -----------------------------------
# Statistiken
# -----------------------------------

col1, col2, col3 = st.columns(3)

col1.metric(
    "Programmpunkte",
    len(events)
)

col2.metric(
    "Veranstaltungsorte",
    events["location"].nunique()
)

col3.metric(
    "Ferienwochen",
    events["week"].nunique()
)

st.divider()

# -----------------------------------
# Such- und Filterfunktionen
# -----------------------------------

st.subheader("🔎 Veranstaltungen finden")

search = st.text_input(
    "Suche nach einer Veranstaltung",
    placeholder="z. B. Schwimmen, Theater, Sport ..."
)

col1, col2 = st.columns(2)

with col1:
    age = st.selectbox(
        "Alter des Kindes",
        ["Alle"] + list(range(3, 19))
    )

with col2:
    weeks = sorted(
        events["week"].dropna().unique().tolist()
    )

    selected_week = st.selectbox(
        "Ferienwoche",
        ["Alle"] + weeks
    )


# -----------------------------------
# Weitere Filter
# -----------------------------------

col3, col4 = st.columns(2)

with col3:
    locations = sorted(
        events["location"].dropna().unique().tolist()
    )

    selected_location = st.selectbox(
        "Veranstaltungsort",
        ["Alle"] + locations
    )

with col4:
    selected_date = st.date_input(
        "Veranstaltungen am",
        value=None
    )

categories = sorted(events["category"].unique().tolist())

selected_category = st.selectbox(
    "Veranstaltungsart",
    ["Alle"] + categories
)

filtered = events.copy()

if search:
    filtered = filtered[
        filtered["title"].str.contains(
            search,
            case=False,
            na=False,
            regex=False
        )
    ]

if age != "Alle":
    filtered = filtered[
        (filtered["min_age"] <= age)
        & (filtered["max_age"] >= age)
        ]

if selected_week != "Alle":
    filtered = filtered[
        filtered["week"] == selected_week
        ]


# Nach Veranstaltungsort filtern
if selected_location != "Alle":
    filtered = filtered[
        filtered["location"] == selected_location
        ]

# Nach Datum filtern
if selected_date is not None:
    date_string = selected_date.isoformat()

    filtered = filtered[
        (filtered["start_date"] <= date_string)
        & (filtered["end_date"] >= date_string)
        ]

if selected_category != "Alle":
    filtered = filtered[
        filtered["category"] == selected_category
        ]

st.divider()

st.subheader(
    f"📅 Veranstaltungen ({len(filtered)})"
)


# -----------------------------------
# Veranstaltungskarten
# -----------------------------------

if filtered.empty:
    st.warning(
        "Keine passenden Veranstaltungen gefunden."
    )
else:
    for _, event in filtered.iterrows():
        show_event_card(event)

