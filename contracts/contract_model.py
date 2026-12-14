
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ContractPartner:
    name: str
    address: str = ""
    phone: str = ""
    email: str = ""
    tax_id: str = ""
    sap_number: str = ""
    partner_type: str = ""


@dataclass
class ContractEvent:
    event_id: str
    title: str
    start_date: str
    end_date: str
    start_time: str
    end_time: str
    location: str
    min_age: Optional[int] = None
    max_age: Optional[int] = None
    capacity: Optional[int] = None
    contract_amount: float = 0.0



@dataclass
class ContractCosts:
    honorarium: float = 0.0
    material: float = 0.0
    room_rental: float = 0.0
    other: float = 0.0

    @property
    def total(self):
        return (
                self.honorarium
                + self.material
                + self.room_rental
                + self.other
        )


@dataclass
class Contract:
    partner: ContractPartner
    events: list[ContractEvent] = field(default_factory=list)
    costs: ContractCosts = field(default_factory=ContractCosts)
    year: int = 2026
    notes: str = ""
