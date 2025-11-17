from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class Item:
    id: str
    name: str
    quantity: int
    location: Optional[str] = None
    sku: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    def to_dict(self):
        return asdict(self)
