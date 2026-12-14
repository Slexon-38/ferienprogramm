
from pathlib import Path

from core.data_loader import load_events
from contracts.contract_model import ContractPartner
from contracts.contract_service import create_contract

BASE_DIR = Path(__file__).resolve().parent.parent

EXCEL_FILE = (
        BASE_DIR
        / "data"
        / "original"
        / "Kalkulation_Herbst_2026_Beispieldatei.xlsm"
)

print("=" * 60)
print("TEST: DYNAMISCHE EXCEL-DATEI")
print("=" * 60)

# 1. Excel-Datei explizit laden
events = load_events(file_path=EXCEL_FILE)

print(f"Excel-Datei: {EXCEL_FILE.name}")
print(f"Geladene Veranstaltungen: {len(events)}")

# 2. Testpartner erstellen
partner = ContractPartner(
    name="Musterverein e.V.",
    address="Musterstraße 12, 65183 Wiesbaden",
    email="kontakt@beispiel.de"
)

# 3. Vertrag mit expliziter Excel-Datei erstellen
contract = create_contract(
    event_ids=["EVT-0035", "EVT-0036"],
    partner=partner,
    file_path=EXCEL_FILE
)

print(f"Vertragspartner: {contract.partner.name}")
print(f"Veranstaltungen im Vertrag: {len(contract.events)}")
print(f"Gesamtbetrag: {contract.costs.total:.2f} €")

# 4. Ergebnis prüfen
assert len(events) == 62
assert len(contract.events) == 2
assert abs(contract.costs.total - 4050.00) < 0.01

print("\nTest erfolgreich!")
