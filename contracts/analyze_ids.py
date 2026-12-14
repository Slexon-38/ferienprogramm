
import sys
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from core.data_loader import load_events


events = load_events()

print("=" * 70)
print("ANALYSE DER ORIGINAL-IDS")
print("=" * 70)

# Nur mehrfach verwendete IDs
duplicates = events[
    events.duplicated(
        subset=["original_id"],
        keep=False
    )
].copy()

duplicates = duplicates.sort_values(
    by="original_id"
)

print(
    f"\nVeranstaltungszeilen mit mehrfacher ID: "
    f"{len(duplicates)}"
)

print(
    f"Unterschiedliche mehrfach verwendete IDs: "
    f"{duplicates['original_id'].nunique()}"
)

print("\nMEHRFACH VERWENDETE IDS")
print("-" * 70)

for original_id, group in duplicates.groupby("original_id"):

    print(f"\nOriginal-ID: {original_id}")

    for _, event in group.iterrows():
        print(
            f"  {event['event_id']} | "
            f"{event['title']} | "
            f"{event['start_date']} bis {event['end_date']}"
        )

print("\n" + "=" * 70)
print("WEITERE STATISTIK")
print("=" * 70)

print(
    f"Fehlende Original-IDs: "
    f"{events['original_id'].isna().sum()}"
)

print(
    f"Eindeutige Original-IDs: "
    f"{events['original_id'].nunique()}"
)
