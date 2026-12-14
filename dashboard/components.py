
from datetime import datetime
from html import escape

import streamlit as st


def format_date(value):
    try:
        return datetime.strptime(
            str(value), "%Y-%m-%d"
        ).strftime("%d.%m.%Y")
    except (ValueError, TypeError):
        return "Keine Angabe"


def format_price(value):
    try:
        return f"{float(value):.2f}".replace(".", ",") + " €"
    except (ValueError, TypeError):
        return "Keine Angabe"


def show_event_card(event):
    title = escape(str(event["title"]))
    category = escape(str(event["category"]))
    location = escape(str(event["location"]))
    start_time = escape(str(event["start_time"]))
    end_time = escape(str(event["end_time"]))

    start_date = format_date(event["start_date"])
    end_date = format_date(event["end_date"])

    price = format_price(event["price"])

    st.markdown(f"""
    <div class="event-card">
        <span class="category-badge">{category}</span>
        <h3>{title}</h3>
        <div class="event-details">
            <div>📅 <strong>Zeitraum:</strong><br>
                {start_date} – {end_date}</div>
            <div>🕒 <strong>Uhrzeit:</strong><br>
                {start_time} – {end_time} Uhr</div>
            <div>📍 <strong>Ort:</strong><br>
                {location}</div>
            <div>👧 <strong>Alter:</strong><br>
                {event["min_age"]}–{event["max_age"]} Jahre</div>
            <div>👥 <strong>Plätze:</strong><br>
                {event["capacity"]}</div>
        </div>
        <div class="price-tag">
            Teilnahmegebühr: {price}
        </div>
    </div>
    """, unsafe_allow_html=True)
