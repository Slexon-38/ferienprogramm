
import json
from pathlib import Path

import pandas as pd

from export.open_data_package import (
    create_open_data_package
)


BASE_DIR = Path(__file__).resolve().parent.parent

EXCEL_FILE = (
        BASE_DIR
        / "data"
        / "original"
        / "Kalkulation_Herbst_2026_Beispieldatei.xlsm"
)

OUTPUT_DIR = (
        BASE_DIR
        / "export"
        / "generated"
        / "ferienprogramm_open_data"
)


print("=" * 60)
print("TEST: OPEN-DATA-PAKET")
print("=" * 60)

# Datenpaket erzeugen
result = create_open_data_package(
    excel_path=EXCEL_FILE,
    output_dir=OUTPUT_DIR
)

print("\nErzeugte Dateien:")

for key in ["csv", "metadata", "quality_report"]:
    path = result[key]
    assert path.exists()
    print(f"  {path.name}")

# CSV prüfen
df = pd.read_csv(
    result["csv"],
    sep=";",
    encoding="utf-8-sig"
)

assert len(df) == 62
assert df["public_id"].is_unique

# Metadaten prüfen
with open(
        result["metadata"],
        encoding="utf-8"
) as file:
    metadata = json.load(file)

assert metadata["record_count"] == 62
assert metadata["publication_status"] == (
    "Entwurf – nicht freigegeben"
)

# Qualitätsbericht prüfen
with open(
        result["quality_report"],
        encoding="utf-8"
) as file:
    quality = json.load(file)

assert quality["critical_error_count"] == 0
assert quality["validation_status"] == "passed"

print("\nErgebnis:")
print(f"Veranstaltungen: {len(df)}")
print(f"Spalten: {len(df.columns)}")
print(
    f"Kritische Fehler: "
    f"{quality['critical_error_count']}"
)
print(
    f"Warnungen: "
    f"{quality['warning_count']}"
)

print("\nOpen-Data-Paket erfolgreich erstellt!")
