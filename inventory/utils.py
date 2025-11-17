from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, Iterable


def current_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def ensure_int(value: Any) -> int:
    if isinstance(value, bool):
        raise ValueError("Quantity must be a whole number")
    try:
        candidate = int(value)
    except (TypeError, ValueError):
        raise ValueError("Quantity must be a whole number")
    if candidate < 0:
        raise ValueError("Quantity must be zero or positive")
    return candidate


def sanitize_text(value: Any) -> str:
    if value is None:
        raise ValueError("Field cannot be empty")
    text = str(value).strip()
    if not text:
        raise ValueError("Field cannot be empty")
    return text


def validate_item_payload(payload: Dict[str, Any], partial: bool = False) -> Dict[str, Any]:
    if not isinstance(payload, dict):
        raise ValueError("Payload must be a JSON object")

    allowed = {"name", "sku", "quantity", "location"}
    filtered: Dict[str, Any] = {}

    for key, value in payload.items():
        if key not in allowed:
            continue
        if key == "quantity":
            filtered[key] = ensure_int(value)
            continue
        filtered[key] = sanitize_text(value)

    if not partial:
        missing = [field for field in allowed if field not in filtered]
        if missing:
            raise ValueError(f"Missing fields: {', '.join(sorted(missing))}")
    elif not filtered:
        raise ValueError("At least one field must be provided for update")

    return filtered


def paginate(items: Iterable[Any], limit: int, offset: int) -> Iterable[Any]:
    return list(items)[offset : offset + limit]
