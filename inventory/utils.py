"""Utility helpers for validation and metadata generation."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict
from uuid import uuid4


class ValidationError(ValueError):
    """Raised when incoming payloads fail validation."""


def utcnow_iso() -> str:
    """Return a timezone-aware ISO8601 timestamp."""

    return datetime.now(timezone.utc).isoformat()


def generate_uuid() -> str:
    """Generate a UUID4 string for new inventory items."""

    return str(uuid4())


def _clean_string(value: Any, field: str) -> str:
    if not isinstance(value, str):
        raise ValidationError(f"'{field}' must be a string")
    trimmed = value.strip()
    if not trimmed:
        raise ValidationError(f"'{field}' can not be empty")
    return trimmed


def _clean_quantity(value: Any) -> int:
    if isinstance(value, bool):
        raise ValidationError("'quantity' must be a positive integer")
    try:
        quantity = int(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError("'quantity' must be a positive integer") from exc
    if quantity < 0:
        raise ValidationError("'quantity' can not be negative")
    return quantity


def validate_item_payload(payload: Dict[str, Any], *, partial: bool = False) -> Dict[str, Any]:
    """Validate create/update payloads, returning normalized data."""

    if not isinstance(payload, dict):
        raise ValidationError("Payload must be a JSON object")

    normalized: Dict[str, Any] = {}
    required_fields = ("name", "quantity", "location", "sku")

    for field in required_fields:
        if field not in payload:
            if not partial:
                raise ValidationError(f"Missing required field '{field}'")
            continue

        value = payload[field]
        if field == "quantity":
            normalized[field] = _clean_quantity(value)
        else:
            normalized[field] = _clean_string(value, field)

    return normalized


def parse_int(value: Any, *, minimum: int = 0, default: int = 0, field: str = "value") -> int:
    """Parse pagination parameters with bounds checking."""

    if value in (None, ""):
        return default
    try:
        parsed = int(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"'{field}' must be an integer") from exc
    if parsed < minimum:
        raise ValidationError(f"'{field}' must be greater than or equal to {minimum}")
    return parsed
