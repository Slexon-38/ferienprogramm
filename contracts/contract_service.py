
import sys
from pathlib import Path
from decimal import Decimal, InvalidOperation

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from core.data_loader import load_events
from contracts.contract_model import (
    Contract,
    ContractPartner,
    ContractEvent,
    ContractCosts,
)


COST_COLUMNS = {
    "honorarium": [
        "Honorar für die Dauer der Veranstaltung",
        "Honorar für Vor-und Nachbereitung",
    ],
    "material": ["Material brutto"],
    "room_rental": ["Raummiete"],
    "other": ["Sonstiges"],
}


def optional_int(value):
    if pd.isna(value):
        return None
    return int(value)


def money(value):
    if pd.isna(value):
        return Decimal("0.00")

    try:
        return Decimal(str(value)).quantize(
            Decimal("0.01")
        )
    except (InvalidOperation, ValueError):
        raise ValueError(
            f"Ungültiger Kostenwert: {value}"
        )


def create_contract(event_ids, partner, file_path=None):
    """
    Erstellt einen Vertragsentwurf aus Excel.
    Prüft die Kosten jeder ausgewählten Veranstaltung.
    """

    events_df = load_events(file_path=file_path)

    if not event_ids:
        raise ValueError(
            "Es wurden keine Veranstaltungen ausgewählt."
        )

    if len(event_ids) != len(set(event_ids)):
        raise ValueError(
            "Eine Veranstaltung wurde mehrfach ausgewählt."
        )

    selected = events_df[
        events_df["event_id"].isin(event_ids)
    ].copy()

    found_ids = set(selected["event_id"])
    missing_ids = set(event_ids) - found_ids

    if missing_ids:
        raise ValueError(
            f"Unbekannte Veranstaltungs-IDs: "
            f"{sorted(missing_ids)}"
        )

    # Reihenfolge entsprechend der Auswahl
    selected = selected.set_index("event_id").loc[
        event_ids
    ].reset_index()

    contract_events = []

    totals = {
        "honorarium": Decimal("0.00"),
        "material": Decimal("0.00"),
        "room_rental": Decimal("0.00"),
        "other": Decimal("0.00"),
    }

    for _, row in selected.iterrows():

        event = ContractEvent(
            event_id=row["event_id"],
            title=str(row["title"]),
            start_date=row["start_date"],
            end_date=row["end_date"],
            start_time=row["start_time"],
            end_time=row["end_time"],
            location=str(row["location"]),
            min_age=optional_int(row["min_age"]),
            max_age=optional_int(row["max_age"]),
            capacity=optional_int(row["capacity"]),
        )

        contract_events.append(event)

        # Kostenpositionen je Veranstaltung berechnen
        event_costs = {}

        for category, columns in COST_COLUMNS.items():
            event_costs[category] = sum(
                (money(row[column]) for column in columns),
                Decimal("0.00"),
            )

        calculated_total = sum(
            event_costs.values(),
            Decimal("0.00"),
        )

        # Gegen Excel-Vertragsbetrag prüfen
        if pd.isna(row["Kosten (Vertrag)"]):
            raise ValueError(
                f"Vertragsbetrag fehlt: {row['event_id']}"
            )

        expected_total = money(row["Kosten (Vertrag)"])

        if abs(calculated_total - expected_total) > Decimal("0.01"):
            raise ValueError(
                f"Kostenabweichung bei {row['event_id']}: "
                f"Berechnet {calculated_total} €, "
                f"Excel {expected_total} €"
            )
        event.contract_amount = float(calculated_total)

        for category, amount in event_costs.items():
            totals[category] += amount

    costs = ContractCosts(
        honorarium=float(totals["honorarium"]),
        material=float(totals["material"]),
        room_rental=float(totals["room_rental"]),
        other=float(totals["other"]),
    )

    return Contract(
        partner=partner,
        events=contract_events,
        costs=costs,
        year=2026,
    )
