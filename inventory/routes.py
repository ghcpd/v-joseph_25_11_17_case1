from __future__ import annotations

from http import HTTPStatus
from typing import List

from flask import Blueprint, current_app, jsonify, request

from .models import Item
from .storage import get_storage
from .utils import ValidationError, parse_int, validate_item_payload

api_bp = Blueprint("api", __name__)


def _storage():
    data_file = current_app.config.get("INVENTORY_DATA_FILE")
    return get_storage(data_file)


def _json_body() -> dict:
    data = request.get_json(silent=True)
    if data is None:
        raise ValidationError("Request body must be valid JSON")
    return data


def _item_or_404(item_id: str):
    return jsonify({"error": "Item not found", "item_id": item_id}), HTTPStatus.NOT_FOUND


@api_bp.errorhandler(ValidationError)
def handle_validation_error(exc: ValidationError):
    return jsonify({"error": str(exc)}), HTTPStatus.BAD_REQUEST


@api_bp.get("/items")
def list_items():
    storage = _storage()
    name_filter = request.args.get("name")
    location_filter = request.args.get("location")
    limit = parse_int(request.args.get("limit"), minimum=1, default=50, field="limit")
    offset = parse_int(request.args.get("offset"), minimum=0, default=0, field="offset")

    items: List[Item] = storage.list_items()
    filtered = []
    for item in items:
        name_match = True
        location_match = True
        if name_filter:
            name_match = name_filter.lower() in item.name.lower()
        if location_filter:
            location_match = location_filter.lower() in item.location.lower()
        if name_match and location_match:
            filtered.append(item)

    total = len(filtered)
    window = filtered[offset : offset + limit]
    return (
        jsonify(
            {
                "items": [item.to_dict() for item in window],
                "total": total,
                "limit": limit,
                "offset": offset,
            }
        ),
        HTTPStatus.OK,
    )


@api_bp.post("/items")
def create_item():
    storage = _storage()
    payload = _json_body()
    normalized = validate_item_payload(payload)
    item = Item.new(normalized)
    storage.add_item(item)
    return jsonify(item.to_dict()), HTTPStatus.CREATED


@api_bp.get("/items/<item_id>")
def get_item(item_id: str):
    storage = _storage()
    item = storage.get_item(item_id)
    if not item:
        return _item_or_404(item_id)
    return jsonify(item.to_dict())


@api_bp.put("/items/<item_id>")
def update_item(item_id: str):
    storage = _storage()
    item = storage.get_item(item_id)
    if not item:
        return _item_or_404(item_id)

    payload = _json_body()
    changes = validate_item_payload(payload, partial=True)
    if not changes:
        raise ValidationError("At least one updatable field must be provided")

    item.apply_changes(changes)
    storage.update_item(item)
    return jsonify(item.to_dict())


@api_bp.delete("/items/<item_id>")
def delete_item(item_id: str):
    storage = _storage()
    deleted = storage.delete_item(item_id)
    if not deleted:
        return _item_or_404(item_id)
    return ("", HTTPStatus.NO_CONTENT)
