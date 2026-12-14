
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from core.data_loader import load_events
from export.csv_exporter import (
    PUBLIC_COLUMNS,
    export_events_to_csv
)
from export.csv_validator import validate_export


BASE_DIR = Path(__file__).resolve().parent.parent

DEFAULT_OUTPUT_DIR = (
        BASE_DIR / "export" / "generated"
        / "ferienprogramm_open_data"
)


def save_json(data, path):
    """Speichert ein Dictionary als lesbare JSON-Datei."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=4
        )


def create_open_data_package(
        excel_path,
        output_dir=None
):
    """
    Erstellt ein Open-Data-Paket mit:
    - Veranstaltungen als CSV
    - Metadaten als JSON
    - Qualitätsbericht als JSON
    """

    excel_path = Path(excel_path)

    if not excel_path.is_file():
        raise FileNotFoundError(
            f"Excel-Datei nicht gefunden: {excel_path}"
        )

    if output_dir is None:
        output_dir = DEFAULT_OUTPUT_DIR

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    export_timestamp = datetime.now(
        timezone.utc
    ).isoformat(timespec="seconds")

    # 1. CSV mit integrierter Validierung erstellen
    csv_path = export_events_to_csv(
        excel_path=excel_path,
        output_path=output_dir / "veranstaltungen.csv"
    )

    # 2. Tatsächlich exportierte CSV einlesen
    public_events = pd.read_csv(
        csv_path,
        sep=";",
        encoding="utf-8-sig",
        dtype={"public_id": "string", "event_id": "string"}
    )

    # 3. Exportierte Daten erneut prüfen
    errors, warnings = validate_export(public_events)

    if errors:
        raise ValueError(
            "Qualitätsprüfung des Datenpakets "
            "fehlgeschlagen:\n"
            + "\n".join(errors)
        )

    # 4. Metadaten erzeugen
    metadata = {
        "title": "Ferienprogramm Wiesbaden – Veranstaltungen",
        "description": (
            "Strukturierte Veranstaltungsdaten "
            "des Ferienprogramms als CSV-Export."
        ),
        "language": "de",
        "format": "CSV",
        "encoding": "UTF-8 mit BOM",
        "delimiter": ";",
        "created_at_utc": export_timestamp,
        "source_file": excel_path.name,
        "record_count": len(public_events),
        "column_count": len(public_events.columns),
        "columns": PUBLIC_COLUMNS,
        "identifier": "public_id",
        "identifier_note": (
            "Die öffentliche ID wird aus der "
            "Veranstaltungsnummer und ausgewählten "
            "Veranstaltungsmerkmalen berechnet. "
            "Bei Änderungen dieser Merkmale kann "
            "sich die ID verändern."
        ),
        "license": None,
        "publisher": None,
        "publication_status": "Entwurf – nicht freigegeben"
    }

    # 5. Qualitätsbericht erzeugen
    quality_report = {
        "checked_at_utc": export_timestamp,
        "record_count": len(public_events),
        "critical_error_count": len(errors),
        "warning_count": len(warnings),
        "errors": errors,
        "warnings": warnings,
        "validation_status": (
            "passed" if not errors else "failed"
        ),
        "checks": [
            "Eindeutige Veranstaltungs-IDs",
            "Vorhandene Veranstaltungstitel",
            "Gültige Datumsangaben",
            "Plausible Uhrzeiten",
            "Plausible Altersgrenzen",
            "Positive Teilnehmerkapazität",
            "Nicht negative Preise",
            "Vorhandene Veranstaltungsorte"
        ]
    }

    # 6. JSON-Dateien speichern
    metadata_path = output_dir / "metadata.json"
    quality_path = output_dir / "quality_report.json"

    save_json(metadata, metadata_path)
    save_json(quality_report, quality_path)

    return {
        "csv": csv_path,
        "metadata": metadata_path,
        "quality_report": quality_path,
        "record_count": len(public_events)
    }
