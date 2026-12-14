
import sys
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from core.data_loader import load_events


def clean_text(value):
    if pd.isna(value):
        return ""
    return str(value).strip()


events = load_events()

print("=" * 65)
print("VERTRAGSPARTNER-ANALYSE")
print("=" * 65)

# Relevante Excel-Spalten
columns = [
    "Wer",
    "Institution",
    "Name des \nReferenten",
    "Vorname des Referenten",
]

# Kontrolle, ob die Spalten existieren
for column in columns:
    if column not in events.columns:
        print(f"ACHTUNG: Spalte fehlt: {repr(column)}")

print("\n1. INSTITUTIONEN")
print("-" * 65)

institutions = (
    events["Institution"]
    .dropna()
    .astype(str)
    .str.strip()
)

print(institutions.value_counts().to_string())

print("\n2. ZUORDNUNG VERANSTALTUNGEN")
print("-" * 65)

for _, event in events.iterrows():
    print(
        f"{event['event_id']} | "
        f"{clean_text(event['title'])} | "
        f"Institution: {clean_text(event['Institution'])} | "
        f"Wer: {clean_text(event['Wer'])}"
    )

print("\n3. STATISTIK")
print("-" * 65)

print(f"Veranstaltungszeilen: {len(events)}")
print(f"Unterschiedliche Institutionen: {institutions.nunique()}")

print("\n4. FEHLENDE INSTITUTIONEN")
print("-" * 65)

missing = events[
    events["Institution"].isna()
]

print(f"Anzahl: {len(missing)}")

for _, event in missing.iterrows():
    print(
        f"{event['event_id']}: {event['title']}"
    )
