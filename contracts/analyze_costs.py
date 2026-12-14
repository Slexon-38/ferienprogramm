
import sys
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from core.data_loader import load_events


events = load_events()

print("=" * 70)
print("KOSTENANALYSE DER EXCEL-DATEI")
print("=" * 70)

# 1. Spalten mit möglichen Kosteninformationen finden

keywords = [
    "honorar",
    "material",
    "miete",
    "kosten",
    "betrag",
    "summe",
    "sonst",
    "vergütung",
    "brutto",
]

cost_columns = [
    col for col in events.columns
    if any(
        keyword in str(col).lower()
        for keyword in keywords
    )
]

print("\n1. MÖGLICHE KOSTENSPALTEN")
print("-" * 70)

for col in cost_columns:
    print(repr(col))

# 2. Ausgewählte Veranstaltungen untersuchen

selected_ids = [
    "EVT-0035",
    "EVT-0036",
    "EVT-0060",
    "EVT-0061",
]

print("\n2. KOSTENDATEN AUSGEWÄHLTER VERANSTALTUNGEN")
print("-" * 70)

selected = events[
    events["event_id"].isin(selected_ids)
]

for _, event in selected.iterrows():

    print(f"\n{event['event_id']}: {event['title']}")

    for col in cost_columns:

        value = event[col]

        if pd.notna(value):
            print(f"  {col}: {value}")

# 3. Belegung der Kostenspalten

print("\n3. BELEGUNG DER KOSTENSPALTEN")
print("-" * 70)

for col in cost_columns:

    filled = events[col].notna().sum()

    print(
        f"{col}: "
        f"{filled} von {len(events)} befüllt"
    )
