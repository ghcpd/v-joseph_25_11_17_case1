"""Data models for the inventory domain."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict

from .utils import generate_uuid, utcnow_iso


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
    def new(cls, data: Dict[str, Any]) -> "Item":
        timestamp = utcnow_iso()
        return cls(
            id=generate_uuid(),
            created_at=timestamp,
            updated_at=timestamp,
            name=data["name"],
            quantity=int(data["quantity"]),
            location=data["location"],
            sku=data["sku"],
        )

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Item":
        return cls(**data)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def apply_changes(self, changes: Dict[str, Any]) -> bool:
        """Update mutable fields and refresh timestamp if needed."""

        updated = False
        for field in ("name", "quantity", "location", "sku"):
            if field in changes and getattr(self, field) != changes[field]:
                setattr(self, field, changes[field])
                updated = True

        if updated:
            self.updated_at = utcnow_iso()
        return updated
