
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from core.data_loader import load_events
from export.csv_exporter import PUBLIC_COLUMNS
from export.open_data_package import create_open_data_package


BASE_DIR = Path(__file__).resolve().parent.parent

EXCEL_FILE = (
        BASE_DIR
        / "data"
        / "original"
        / "Kalkulation_Herbst_2026_Beispieldatei.xlsm"
)

print("=" * 60)
print("INTEGRATIONSTEST: OPEN DATA")
print("=" * 60)

source_events = load_events(file_path=EXCEL_FILE)

# Temporärer Ordner wird nach dem Test gelöscht
with TemporaryDirectory() as temp_dir:

    result = create_open_data_package(
        excel_path=EXCEL_FILE,
        output_dir=temp_dir
    )

    csv_path = Path(result["csv"])
    metadata_path = Path(result["metadata"])
    quality_path = Path(result["quality_report"])

    # 1. Alle Dateien vorhanden?
    assert csv_path.is_file()
    assert metadata_path.is_file()
    assert quality_path.is_file()
    print("✓ Alle drei Dateien erstellt")

    # 2. CSV prüfen
    df = pd.read_csv(
        csv_path,
        sep=";",
        encoding="utf-8-sig",
        dtype={"public_id": "string", "event_id": "string"}
    )

    assert len(df) == len(source_events)
    assert list(df.columns) == PUBLIC_COLUMNS
    assert df["public_id"].is_unique
    assert df["public_id"].notna().all()
    print("✓ CSV-Struktur und IDs korrekt")

    # 3. Keine internen Spalten?
    assert set(df.columns) == set(PUBLIC_COLUMNS)
    print("✓ Nur freigegebene Exportspalten enthalten")

    # 4. Metadaten prüfen
    with metadata_path.open(encoding="utf-8") as file:
        metadata = json.load(file)

    assert metadata["record_count"] == len(df)
    assert metadata["column_count"] == len(df.columns)
    assert metadata["publication_status"] == (
        "Entwurf – nicht freigegeben"
    )
    print("✓ Metadaten konsistent")

    # 5. Qualitätsbericht prüfen
    with quality_path.open(encoding="utf-8") as file:
        quality = json.load(file)

    assert quality["record_count"] == len(df)
    assert quality["critical_error_count"] == 0
    assert quality["validation_status"] == "passed"
    print("✓ Qualitätsbericht korrekt")

    print("\nExportierte Veranstaltungen:", len(df))
    print("Exportierte Spalten:", len(df.columns))

print("\nALLE INTEGRATIONSTESTS ERFOLGREICH!")
