
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from contracts.contract_model import ContractPartner
from contracts.contract_service import create_contract


partner = ContractPartner(
    name="Musterverein e.V.",
    address="Musterstraße 1, 65183 Wiesbaden",
    email="kontakt@example.org",
    partner_type="Organisation",
)

# Zwei Veranstaltungen aus unserer Excel-Datei
selected_ids = [
    "EVT-0035",
    "EVT-0036",
]

contract = create_contract(
    event_ids=selected_ids,
    partner=partner,
)

print("=" * 60)
print("VERTRAGSENTWURF AUS EXCEL")
print("=" * 60)

print("\nVertragspartner:", contract.partner.name)
print("Veranstaltungen:", len(contract.events))

for event in contract.events:
    print(f"\n{event.event_id}: {event.title}")
    print(f"  Datum: {event.start_date} bis {event.end_date}")
    print(f"  Uhrzeit: {event.start_time} - {event.end_time}")
    print(f"  Ort: {event.location}")
    print(f"  Alter: {event.min_age} - {event.max_age}")
    print(f"  Plätze: {event.capacity}")

assert len(contract.events) == 2
assert contract.events[0].event_id == "EVT-0035"
assert contract.events[1].event_id == "EVT-0036"


print("\nKOSTENÜBERSICHT")
print("-" * 60)

print(f"Honorar: {contract.costs.honorarium:.2f} €")
print(f"Material: {contract.costs.material:.2f} €")
print(f"Raummiete: {contract.costs.room_rental:.2f} €")
print(f"Sonstiges: {contract.costs.other:.2f} €")

print("-" * 60)
print(f"GESAMT: {contract.costs.total:.2f} €")

assert contract.costs.total == 4050.0


print("\nTest erfolgreich!")
