
import sys
from pathlib import Path
from decimal import Decimal, InvalidOperation

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from core.data_loader import load_events


def money(value):
    if pd.isna(value):
        return None

    try:
        return Decimal(str(value)).quantize(
            Decimal("0.01")
        )
    except (InvalidOperation, ValueError):
        return None


events = load_events()

cost_columns = {
    "honorarium": "Honorar für die Dauer der Veranstaltung",
    "preparation": "Honorar für Vor-und Nachbereitung",
    "material": "Material brutto",
    "room_rental": "Raummiete",
    "other": "Sonstiges",
}

print("=" * 70)
print("ERWEITERTE KOSTENVALIDIERUNG")
print("=" * 70)

valid = 0
invalid = 0
missing_values = 0
missing_totals = 0

missing_by_column = {
    key: 0 for key in cost_columns
}

for _, event in events.iterrows():

    components = {}
    missing_fields = []

    for key, column in cost_columns.items():

        value = money(event[column])

        if value is None:
            missing_fields.append(key)
            missing_by_column[key] += 1
            value = Decimal("0.00")

        components[key] = value

    expected = money(event["Kosten (Vertrag)"])

    if expected is None:
        missing_totals += 1
        print(
            f"\nFEHLENDER VERTRAGSBETRAG: "
            f"{event['event_id']}"
        )
        continue

    calculated = sum(
        components.values(),
        Decimal("0.00")
    )

    difference = calculated - expected

    if missing_fields:
        missing_values += 1

    if abs(difference) <= Decimal("0.01"):
        valid += 1
    else:
        invalid += 1

        print(
            f"\nABWEICHUNG: {event['event_id']} "
            f"- {event['title']}"
        )
        print(f"  Berechnet: {calculated:.2f} €")
        print(f"  Excel: {expected:.2f} €")
        print(f"  Differenz: {difference:.2f} €")
        print(f"  Leere Felder: {missing_fields}")

print("\n" + "=" * 70)
print("ERGEBNIS")
print("=" * 70)

print(f"Veranstaltungen insgesamt: {len(events)}")
print(f"Übereinstimmende Summen: {valid}")
print(f"Abweichende Summen: {invalid}")
print(f"Fehlende Vertragsbeträge: {missing_totals}")
print(f"Zeilen mit leeren Kostenfeldern: {missing_values}")

print("\nLEERE FELDER NACH KOSTENART")
print("-" * 70)

for key, count in missing_by_column.items():
    print(f"{key}: {count}")
