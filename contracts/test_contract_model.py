
from contract_model import (
    Contract,
    ContractPartner,
    ContractEvent,
    ContractCosts,
)


partner = ContractPartner(
    name="Musterverein e.V.",
    address="Musterstraße 1, 65183 Wiesbaden",
    email="kontakt@example.org",
    partner_type="Organisation",
)

event1 = ContractEvent(
    event_id="EVT-0035",
    title="Klettern (Nordwand) 15 Kids",
    start_date="2026-10-05",
    end_date="2026-10-09",
    start_time="09:00",
    end_time="16:00",
    location="Wiesbaden",
    min_age=8,
    max_age=14,
    capacity=15,
)

event2 = ContractEvent(
    event_id="EVT-0036",
    title="Klettern (Nordwand) 15 Kids",
    start_date="2026-10-12",
    end_date="2026-10-16",
    start_time="09:00",
    end_time="16:00",
    location="Wiesbaden",
    min_age=8,
    max_age=14,
    capacity=15,
)

costs = ContractCosts(
    honorarium=800.00,
    material=100.00,
    room_rental=150.00,
)

contract = Contract(
    partner=partner,
    events=[event1, event2],
    costs=costs,
)

print("VERTRAGSTEST")
print("-" * 50)
print("Vertragspartner:", contract.partner.name)
print("Veranstaltungen:", len(contract.events))

for event in contract.events:
    print("-", event.title, event.start_date)

print("Gesamtbetrag:", f"{contract.costs.total:.2f} €")

assert len(contract.events) == 2
assert contract.costs.total == 1050.0

print("\nTest erfolgreich!")
