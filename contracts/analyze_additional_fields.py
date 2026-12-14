
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from core.data_loader import load_events

events = load_events()

columns = [
    "FB",
    "ESSEN Zustän-digkeit",
    "BETREUER Ferienprogramm",
    "BETREUER Extern",
    "Weitere Absprachen ?",
    "Status Vertrag",
]

print("=" * 65)
print("ANALYSE WEITERER VERTRAGSFELDER")
print("=" * 65)

for column in columns:
    print(f"\n{column}")
    print("-" * 65)

    values = events[column].value_counts(
        dropna=False
    )

    print(values.to_string())

print("\n" + "=" * 65)
print("TESTVERANSTALTUNGEN")
print("=" * 65)

selected = events[
    events["event_id"].isin(["EVT-0035", "EVT-0036"])
]

print(
    selected[["event_id"] + columns].to_string(
        index=False
    )
)
