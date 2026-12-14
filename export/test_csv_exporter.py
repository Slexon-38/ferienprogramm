
from pathlib import Path
import pandas as pd

from export.csv_exporter import (
    export_events_to_csv,
    PUBLIC_COLUMNS
)
from export.csv_validator import validate_export

BASE_DIR = Path(__file__).resolve().parent.parent

EXCEL_FILE = (
        BASE_DIR
        / "data"
        / "original"
        / "Kalkulation_Herbst_2026_Beispieldatei.xlsm"
)

OUTPUT_FILE = (
        BASE_DIR
        / "export"
        / "generated"
        / "ferienprogramm_test.csv"
)


print("=" * 60)
print("TEST: OPEN-DATA-EXPORT")
print("=" * 60)

# CSV erzeugen
csv_path = export_events_to_csv(
    excel_path=EXCEL_FILE,
    output_path=OUTPUT_FILE
)

# CSV erneut einlesen
df = pd.read_csv(
    csv_path,
    sep=";",
    encoding="utf-8-sig"
)

print(f"CSV-Datei: {csv_path.name}")
print(f"Exportierte Veranstaltungen: {len(df)}")
print(f"Exportierte Spalten: {len(df.columns)}")

print("\nErste fünf Veranstaltungen:")
print(
    df[["event_id", "title", "start_date"]]
    .head()
    .to_string(index=False)
)

# Automatische Prüfungen
assert len(df) == 62
assert list(df.columns) == PUBLIC_COLUMNS
assert df["event_id"].is_unique

# Interne Daten dürfen nicht enthalten sein
for forbidden in [
    "Kosten (Vertrag)",
    "Status Vertrag",
    "Name des \nReferenten",
]:
    assert forbidden not in df.columns

print("\nAlle Prüfungen erfolgreich!")


print("\n" + "=" * 60)
print("DATENQUALITÄTSPRÜFUNG")
print("=" * 60)

errors, warnings = validate_export(df)

print(f"Kritische Fehler: {len(errors)}")
print(f"Warnungen: {len(warnings)}")

if errors:
    print("\nKRITISCHE FEHLER:")
    for error in errors:
        print(f"  - {error}")

if warnings:
    print("\nWARNUNGEN:")
    for warning in warnings:
        print(f"  - {warning}")

if not errors:
    print("\nValidierung erfolgreich!")
else:
    print("\nValidierung fehlgeschlagen!")


assert df["public_id"].notna().all()
assert df["public_id"].is_unique

print("Öffentliche Veranstaltungs-IDs erfolgreich geprüft!")


