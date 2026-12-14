
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from contracts.contract_model import ContractPartner
from contracts.contract_service import create_contract
from contracts.word_generator import generate_word_contract


partner = ContractPartner(
    name="Musterverein e.V.",
    address="Musterstraße 12, 65183 Wiesbaden",
    phone="",
    email="",
)

contract = create_contract(
    event_ids=["EVT-0035", "EVT-0036"],
    partner=partner,
)

output_path = generate_word_contract(
    contract,
    filename="Vertrag_Musterverein_2026.docx",
)

print("=" * 60)
print("WORD-VERTRAG ERSTELLT")
print("=" * 60)

print(f"Vertragspartner: {contract.partner.name}")
print(f"Veranstaltungen: {len(contract.events)}")
print(f"Gesamtbetrag: {contract.costs.total:.2f} €")
print(f"Datei: {output_path}")

assert output_path.exists()

print("\nTest erfolgreich!")
