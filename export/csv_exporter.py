
from pathlib import Path
import pandas as pd

from core.data_loader import load_events
from export.csv_validator import validate_export
from export.event_identifiers import create_public_id


# Ausschließlich öffentliche Spalten exportieren
PUBLIC_COLUMNS = [
    "public_id",
    "event_id",
    "title",
    "category",
    "start_date",
    "end_date",
    "start_time",
    "end_time",
    "location",
    "min_age",
    "max_age",
    "capacity",
    "price",
]


def export_events_to_csv(
        excel_path=None,
        output_path=None
):
    """
    Exportiert öffentliche Veranstaltungsdaten
    aus der Excel-Datei als CSV.
    """

    # 1. Excel-Datei einlesen
    events = load_events(file_path=excel_path)

    # Reihenfolgeunabhängige öffentliche IDs erzeugen
    events["public_id"] = events.apply(
        create_public_id,
        axis=1
    )

    # Prüfen, ob mehrere Veranstaltungen dieselbe ID erhalten
    duplicate_ids = events["public_id"].duplicated(
        keep=False
    )

    if duplicate_ids.any():
        duplicates = events.loc[
            duplicate_ids,
            ["event_id", "title", "public_id"]
        ]

        raise ValueError(
            "Open-Data-Export abgebrochen: "
            "Nicht eindeutige öffentliche IDs.\n"
            + duplicates.to_string(index=False)
        )

    # 2. Benötigte Spalten überprüfen
    missing_columns = [
        column
        for column in PUBLIC_COLUMNS
        if column not in events.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Fehlende Spalten: {missing_columns}"
        )

    # 3. Nur öffentliche Daten übernehmen
    public_events = events[PUBLIC_COLUMNS].copy()


    # 4. Datenqualität vor dem Export prüfen
    errors, warnings = validate_export(public_events)

    if errors:
        error_details = "\n".join(
            f"- {error}" for error in errors
        )

        raise ValueError(
            "CSV-Export abgebrochen.\n"
            f"Es wurden {len(errors)} kritische Fehler gefunden:\n"
            f"{error_details}"
        )

    # Warnungen ausgeben
    if warnings:
        print(
            f"Open-Data-Export: "
            f"{len(warnings)} Warnungen gefunden."
        )

        for warning in warnings:
            print(f"  - {warning}")

    # 5. Fehlende Werte vereinheitlichen
    public_events = public_events.fillna("")


    # 6. Speicherort bestimmen
    if output_path is None:
        output_path = (
                Path(__file__).resolve().parent
                / "generated"
                / "ferienprogramm_open_data.csv"
        )

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # 7. CSV exportieren
    public_events.to_csv(
        output_path,
        index=False,
        sep=";",
        encoding="utf-8-sig"
    )

    return output_path
