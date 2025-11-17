from datetime import datetime
import re
from flask import current_app


def now_iso():
    return datetime.utcnow().isoformat() + 'Z'


def validate_item_payload(payload):
    if not isinstance(payload, dict):
        return False, 'invalid payload format'
    if 'name' not in payload or not isinstance(payload['name'], str) or not payload['name'].strip():
        return False, 'name is required'
    if 'quantity' not in payload:
        return False, 'quantity is required'
    try:
        int(payload['quantity'])
    except Exception:
        return False, 'quantity must be integer'
    if 'location' not in payload:
        payload['location'] = ''
    if 'sku' not in payload:
        payload['sku'] = ''
    return True, None
