
from pathlib import Path
from datetime import datetime, time
import re

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent

EXCEL_PATH = (
        BASE_DIR
        / "data"
        / "original"
        / "Kalkulation_Herbst_2026_Beispieldatei.xlsm"
)


COLUMN_MAPPING = {
    "Verwendungszweck": "title",
    "ID-Nr.": "original_id",
    "WOCHE": "week",
    "Datum Anfang": "start_date",
    "Datum Ende": "end_date",
    "Uhrzeit von": "start_time",
    "Uhrzeit bis": "end_time",
    "Ort": "location",
    "Alter von": "min_age",
    "Alter bis": "max_age",
    "Anzahl TN": "capacity",
    "TN-Gebühr": "price",
}


PUBLIC_COLUMNS = [
    "event_id",
    "title",
    "week",
    "start_date",
    "end_date",
    "start_time",
    "end_time",
    "location",
    "min_age",
    "max_age",
    "capacity",
    "price",
    "category"
]


def parse_price(value):
    """Wandelt deutsche Geldbeträge in Zahlen um."""

    if pd.isna(value):
        return None

    if isinstance(value, (int, float)):
        return float(value)

    text = str(value).strip()
    text = re.sub(r"[^\d,.\-]", "", text)

    if not text:
        return None

    if "," in text:
        text = text.replace(".", "").replace(",", ".")

    try:
        return float(text)
    except ValueError:
        return None


def parse_time(value):
    """Vereinheitlicht Uhrzeitangaben."""

    if pd.isna(value):
        return None

    if isinstance(value, (datetime, time)):
        return value.strftime("%H:%M")

    text = str(value).strip()

    try:
        return pd.to_datetime(
            text, format="%H:%M:%S"
        ).strftime("%H:%M")
    except (ValueError, TypeError):
        return text



def detect_category(title):
    """Ordnet Veranstaltungen vorläufig einer Kategorie zu."""

    title = str(title).lower()

    categories = {
        "Sport & Bewegung": [
            "schwimmen", "fußball", "volleyball",
            "tischtennis", "klettern", "bouldern",
            "skateboard", "parkour", "trampolin",
            "fahrrad", "breakdance", "pferd",
            "hobby-horsing"
        ],
        "Kreativität & Kunst": [
            "graffiti", "streetart", "schmuck",
            "drachen", "theater", "zirkus",
            "kreativ"
        ],
        "Natur & Tiere": [
            "wald", "natur", "fasanerie",
            "tierpark", "biberbau"
        ],
        "Technik & Medien": [
            "programmieren", "medien",
            "power point", "mathematikum",
            "technik"
        ],
        "Kochen & Ernährung": [
            "kochen", "backen", "vegetarisch"
        ]
    }

    for category, keywords in categories.items():
        if any(word in title for word in keywords):
            return category

    return "Sonstiges"


def load_events(file_path=None):
    """Lädt und normalisiert die Veranstaltungen."""

    # Standarddatei verwenden, falls keine Datei übergeben wurde
    if file_path is None:
        file_path = EXCEL_PATH

    file_path = Path(file_path)

    if not file_path.is_file():
        raise FileNotFoundError(
            f"Excel-Datei nicht gefunden: {file_path}"
        )

    if file_path.suffix.lower() not in (".xlsx", ".xlsm"):
        raise ValueError(
            "Es werden nur .xlsx- und .xlsm-Dateien unterstützt."
        )

    df = pd.read_excel(
        file_path,
        sheet_name="Übersicht",
        engine="openpyxl"
    )

    # Nur Zeilen mit Veranstaltungstitel
    df = df.dropna(
        subset=["Verwendungszweck"]
    ).copy()

    # Originalzeile für spätere Nachvollziehbarkeit
    df["source_row"] = df.index + 2

    # Spalten vereinheitlichen
    df = df.rename(columns=COLUMN_MAPPING)

    # Technische ID, unabhängig von Excel-ID
    df["event_id"] = [
        f"EVT-{i:04d}"
        for i in range(1, len(df) + 1)
    ]

    # Datum normalisieren
    for col in ["start_date", "end_date"]:
        df[col] = pd.to_datetime(
            df[col], errors="coerce"
        ).dt.strftime("%Y-%m-%d")

    # Uhrzeiten normalisieren
    for col in ["start_time", "end_time"]:
        df[col] = df[col].apply(parse_time)

    # Teilnahmegebühren normalisieren
    df["price"] = df["price"].apply(parse_price)

    # Numerische Felder
    for col in [
        "week", "min_age", "max_age", "capacity"
    ]:
        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        ).astype("Int64")

    # Texte bereinigen
    for col in ["title", "location"]:
        df[col] = df[col].astype("string").str.strip()

    df["category"] = df["title"].apply(detect_category)

    return df


def get_public_events():
    """Gibt ausschließlich öffentliche Daten zurück."""

    df = load_events()
    return df[PUBLIC_COLUMNS].copy()


if __name__ == "__main__":

    events = load_events()
    public_events = get_public_events()

    print("Import erfolgreich!")
    print(f"Veranstaltungen: {len(events)}")

    print("\nÖffentliche Daten:")
    print(public_events.head().to_string(index=False))

    print("\nFehlende Werte:")
    print(public_events.isna().sum())
