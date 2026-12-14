
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

EXCEL_PATH = (
        BASE_DIR
        / "data"
        / "original"
        / "Kalkulation_Herbst_2026_Beispieldatei.xlsm"
)

# Excel-Datei einlesen
df = pd.read_excel(
    EXCEL_PATH,
    sheet_name="Übersicht",
    engine="openpyxl"
)

# Nur Zeilen mit Veranstaltungstitel
events = df.dropna(
    subset=["Verwendungszweck"]
).copy()

print("=" * 60)
print("1. SPALTENANALYSE")
print("=" * 60)

for col in events.columns:
    count = events[col].notna().sum()
    print(f"{str(col):35} | Befüllt: {count:3}/{len(events)}")

print("\n" + "=" * 60)
print("2. VERANSTALTUNGEN")
print("=" * 60)

for index, row in events.iterrows():
    print(f"{index}: {row['Verwendungszweck']}")

print("\n" + "=" * 60)
print("3. BEISPIELDATENSATZ")
print("=" * 60)

# Alle vorhandenen Werte der ersten Veranstaltung
first_event = events.iloc[0]

for col, value in first_event.items():
    if pd.notna(value):
        print(f"{col}: {value}")

print("\n" + "=" * 60)
print("4. MÖGLICHE DOPPELTE IDS")
print("=" * 60)

if "ID-Nr." in events.columns:
    ids = events["ID-Nr."].dropna()
    print(f"Vorhandene IDs: {len(ids)}")
    print(f"Unterschiedliche IDs: {ids.nunique()}")
    print(f"Doppelte IDs: {ids.duplicated().sum()}")
else:
    print("Spalte 'ID-Nr.' nicht gefunden.")
