from dataclasses import dataclass, asdict
from datetime import datetime
import uuid


@dataclass
class Item:
    id: str
    name: str
    quantity: int
    location: str
    sku: str
    created_at: str
    updated_at: str

    @classmethod
    def create(cls, name: str, quantity: int, location: str, sku: str):
        now = datetime.utcnow().isoformat() + 'Z'
        return cls(
            id=str(uuid.uuid4()),
            name=name,
            quantity=int(quantity),
            location=location,
            sku=sku,
            created_at=now,
            updated_at=now,
        )

    def to_dict(self):
        return asdict(self)
