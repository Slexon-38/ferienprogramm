
from pathlib import Path
import pandas as pd

from core.data_loader import load_events
from export.event_identifiers import create_public_id


BASE_DIR = Path(__file__).resolve().parent.parent

EXCEL_FILE = (
        BASE_DIR
        / "data"
        / "original"
        / "Kalkulation_Herbst_2026_Beispieldatei.xlsm"
)

events = load_events(file_path=EXCEL_FILE)

# Öffentliche IDs berechnen
events["public_id"] = events.apply(
    create_public_id,
    axis=1
)

# Datensätze mit doppelten öffentlichen IDs finden
duplicates = events[
    events["public_id"].duplicated(keep=False)
].copy()

print("=" * 70)
print("ANALYSE DOPPELTER VERANSTALTUNGS-IDS")
print("=" * 70)

print(f"\nBetroffene Veranstaltungen: {len(duplicates)}")

for public_id, group in duplicates.groupby("public_id"):

    print(f"\nÖffentliche ID: {public_id}")
    print(f"Interne IDs: {group['event_id'].tolist()}")

    # Nur Spalten anzeigen, deren Werte sich unterscheiden
    different_columns = []

    for column in events.columns:
        if column == "event_id":
            continue

        values = group[column].astype(str).unique()

        if len(values) > 1:
            different_columns.append(column)

    print("\nUnterschiedliche Felder:")

    if different_columns:
        print(
            group[
                ["event_id"] + different_columns
                ].to_string(index=False)
        )
    else:
        print("Keine Unterschiede in den geladenen Daten.")

    print("\nIdentitätsmerkmale:")
    print(
        group[
            [
                "event_id",
                "title",
                "start_date",
                "end_date",
                "start_time",
                "end_time",
                "location",
            ]
        ].to_string(index=False)
    )
