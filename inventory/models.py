from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Any, Dict

from .utils import current_timestamp, ensure_int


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
    def create(cls, payload: Dict[str, Any]) -> "Item":
        now = current_timestamp()
        return cls(
            id=str(uuid.uuid4()),
            name=payload["name"].strip(),
            quantity=ensure_int(payload["quantity"]),
            location=payload["location"].strip(),
            sku=payload["sku"].strip(),
            created_at=now,
            updated_at=now,
        )

    @classmethod
    def from_record(cls, record: Dict[str, Any]) -> "Item":
        return cls(**record)

    def update(self, payload: Dict[str, Any]) -> "Item":
        if "name" in payload:
            self.name = payload["name"].strip()
        if "quantity" in payload:
            self.quantity = ensure_int(payload["quantity"])
        if "location" in payload:
            self.location = payload["location"].strip()
        if "sku" in payload:
            self.sku = payload["sku"].strip()
        self.updated_at = current_timestamp()
        return self

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "quantity": self.quantity,
            "location": self.location,
            "sku": self.sku,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
