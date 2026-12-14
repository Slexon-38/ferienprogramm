
from pathlib import Path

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

# IDs in ursprünglicher Reihenfolge
original_ids = events.apply(
    create_public_id,
    axis=1
).tolist()

# Zeilenreihenfolge verändern
shuffled = events.sample(
    frac=1,
    random_state=42
)

shuffled_ids = shuffled.apply(
    create_public_id,
    axis=1
).tolist()

# Die Menge der IDs muss gleich bleiben
assert set(original_ids) == set(shuffled_ids)

# IDs müssen eindeutig sein
assert len(original_ids) == len(set(original_ids))

print("IDs bleiben bei geänderter Zeilenreihenfolge erhalten.")
print("Alle öffentlichen IDs sind eindeutig.")
print("Test erfolgreich!")
