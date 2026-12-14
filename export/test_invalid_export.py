
from pathlib import Path
from unittest.mock import patch

from core.data_loader import load_events
from export.csv_exporter import export_events_to_csv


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
        / "ungueltiger_export.csv"
)

# Gültige Daten laden und einen Fehler einbauen
events = load_events(file_path=EXCEL_FILE).copy()
events.loc[events.index[0], "title"] = ""

# Eventuell vorhandene alte Testdatei entfernen
OUTPUT_FILE.unlink(missing_ok=True)

# Dem Export die manipulierten Testdaten übergeben
with patch(
        "export.csv_exporter.load_events",
        return_value=events
):
    try:
        export_events_to_csv(
            excel_path=EXCEL_FILE,
            output_path=OUTPUT_FILE
        )

        raise AssertionError(
            "FEHLER: Der ungültige Export wurde nicht blockiert!"
        )

    except ValueError as error:
        if "CSV-Export abgebrochen" not in str(error):
            raise

        print("Export wurde korrekt blockiert.")
        print(error)

assert not OUTPUT_FILE.exists(), (
    "Es wurde trotz Validierungsfehler eine CSV erstellt."
)

print("\nSicherheitstest erfolgreich!")
