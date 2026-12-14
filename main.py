
from pathlib import Path
import pandas as pd

# Pfad zur ursprünglichen Excel-Datei
BASE_DIR = Path(__file__).resolve().parent
EXCEL_PATH = (
        BASE_DIR
        / "data"
        / "original"
        / "Kalkulation_Herbst_2026_Beispieldatei.xlsm"
)

# 1. Tabellenblätter anzeigen
excel = pd.ExcelFile(EXCEL_PATH, engine="openpyxl")

print("Verfügbare Tabellenblätter:")
for sheet in excel.sheet_names:
    print(f" - {sheet}")

# 2. Veranstaltungsübersicht einlesen
df = pd.read_excel(
    EXCEL_PATH,
    sheet_name="Übersicht",
    engine="openpyxl"
)

print(f"\nEingelesene Zeilen: {len(df)}")
print(f"Eingelesene Spalten: {len(df.columns)}")

# 3. Nur Zeilen mit Veranstaltungstitel
if "Verwendungszweck" in df.columns:
    events = df.dropna(
        subset=["Verwendungszweck"]
    ).copy()

    print(
        f"\nZeilen mit Veranstaltungstitel: "
        f"{len(events)}"
    )

    # Erste fünf Veranstaltungen anzeigen
    print("\nBeispiele:")
    print(events["Verwendungszweck"].head(5))
else:
    print("\nSpaltenüberschriften:")
    print(df.columns.tolist())
