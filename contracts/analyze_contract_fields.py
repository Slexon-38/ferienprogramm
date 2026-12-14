
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from core.data_loader import load_events

events = load_events()

print("=" * 65)
print("VERFÜGBARE EXCEL-FELDER FÜR DEN VERTRAG")
print("=" * 65)

for index, column in enumerate(events.columns, start=1):
    print(f"{index:02d}. {column}")

print("\n" + "=" * 65)
print("VERANSTALTUNGSORTE DER TESTVERANSTALTUNGEN")
print("=" * 65)

selected = events[
    events["event_id"].isin(["EVT-0035", "EVT-0036"])
]

for _, event in selected.iterrows():
    print(f"{event['event_id']}: {event['location']}")
