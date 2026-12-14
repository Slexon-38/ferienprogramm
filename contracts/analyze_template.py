
from pathlib import Path
from docx import Document

BASE_DIR = Path(__file__).resolve().parent.parent

TEMPLATE_PATH = (
        BASE_DIR
        / "contracts"
        / "Jahresvereinbarung_Muster_Hackathon_2026.docx"
)

if not TEMPLATE_PATH.exists():
    raise FileNotFoundError(
        f"Word-Vorlage nicht gefunden: {TEMPLATE_PATH}"
    )

document = Document(TEMPLATE_PATH)

print("=" * 70)
print("ANALYSE DER WORD-VERTRAGSVORLAGE")
print("=" * 70)

print(f"\nTabellen insgesamt: {len(document.tables)}")
print(f"Abschnitte insgesamt: {len(document.sections)}")

for table_index, table in enumerate(document.tables):

    print("\n" + "=" * 70)
    print(f"TABELLE {table_index}")
    print("=" * 70)

    print(f"Zeilen: {len(table.rows)}")
    print(f"Spalten: {len(table.columns)}")

    for row_index, row in enumerate(table.rows):

        cells = []

        for cell_index, cell in enumerate(row.cells):

            text = cell.text.strip()
            text = " ".join(text.split())

            # Lange Texte für die Analyse kürzen
            if len(text) > 90:
                text = text[:87] + "..."

            cells.append(
                f"[{cell_index}] {text}"
            )

        print(
            f"Zeile {row_index}: "
            + " | ".join(cells)
        )

print("\n" + "=" * 70)
print("ANALYSE ABGESCHLOSSEN")
print("=" * 70)
