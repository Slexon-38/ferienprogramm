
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

# Erste Veranstaltung als Testdatensatz
original = events.iloc[0].copy()
original_id = create_public_id(original)


def test_change(field, new_value, should_change):
    modified = original.copy()
    modified[field] = new_value

    new_id = create_public_id(modified)
    has_changed = new_id != original_id

    assert has_changed == should_change, (
        f"Unerwartetes Verhalten bei {field}"
    )

    result = "geändert" if has_changed else "unverändert"
    print(f"{field}: ID {result}")


print("=" * 60)
print("STABILITÄTSTEST ÖFFENTLICHER IDS")
print("=" * 60)

test_change("price", 999, False)
test_change("capacity", 999, False)
test_change("title", "Geänderter Titel", True)
test_change("location", "Anderer Veranstaltungsort", True)
test_change("Nr.", 9999, True)

print("\nAlle Stabilitätstests erfolgreich!")
