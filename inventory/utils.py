import uuid
from datetime import datetime
from typing import Tuple, Dict, Any


def generate_id() -> str:
    return str(uuid.uuid4())


def now_iso() -> str:
    return datetime.utcnow().replace(microsecond=0).isoformat() + "Z"


def validate_item(payload: Dict[str, Any], require_all: bool = True) -> Tuple[bool, str]:
    """Validate incoming payload. If require_all is True, name and quantity are required.
    Returns (is_valid, message)
    """
    if not isinstance(payload, dict):
        return False, "Payload must be a JSON object"
    if require_all:
        if "name" not in payload:
            return False, "'name' is required"
        if "quantity" not in payload:
            return False, "'quantity' is required"
    if "name" in payload and not isinstance(payload["name"], str):
        return False, "'name' must be a string"
    if "quantity" in payload:
        try:
            int(payload["quantity"])
        except Exception:
            return False, "'quantity' must be an integer"
    if "location" in payload and payload["location"] is not None and not isinstance(payload["location"], str):
        return False, "'location' must be a string"
    if "sku" in payload and payload["sku"] is not None and not isinstance(payload["sku"], str):
        return False, "'sku' must be a string"
    return True, ""
