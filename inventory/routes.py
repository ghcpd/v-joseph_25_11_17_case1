from __future__ import annotations

from typing import Any, Dict

from flask import Blueprint, jsonify, request

from .models import Item
from .storage import JSONLStorage
from .utils import validate_item_payload


def create_items_blueprint(storage: JSONLStorage) -> Blueprint:
    bp = Blueprint("items", __name__)

    def respond_error(message: str, status_code: int = 400):
        return jsonify({"error": message}), status_code

    @bp.route("", methods=["POST"])
    def create_item():
        data = request.get_json()
        if data is None:
            return respond_error("Request body must be JSON")
        try:
            payload = validate_item_payload(data)
        except ValueError as exc:
            return respond_error(str(exc))
        item = Item.create(payload)
        created = storage.create_item(item)
        return jsonify(created), 201

    @bp.route("", methods=["GET"])
    def list_items():
        limit = request.args.get("limit", default=25, type=int)
        offset = request.args.get("offset", default=0, type=int)
        name_filter = request.args.get("name")
        location_filter = request.args.get("location")
        limit = max(1, min(limit or 25, 100))
        offset = max(0, offset or 0)
        filters: Dict[str, Any] = {}
        if name_filter:
            filters["name"] = name_filter
        if location_filter:
            filters["location"] = location_filter
        items = storage.list_items(filters=filters, limit=limit, offset=offset)
        return jsonify(items)

    @bp.route("/<item_id>", methods=["GET"])
    def get_item(item_id: str):
        item = storage.get_item(item_id)
        if not item:
            return respond_error("Item not found", 404)
        return jsonify(item)

    @bp.route("/<item_id>", methods=["PUT"])
    def update_item(item_id: str):
        data = request.get_json()
        if data is None:
            return respond_error("Request body must be JSON")
        try:
            payload = validate_item_payload(data, partial=True)
        except ValueError as exc:
            return respond_error(str(exc))
        updated = storage.update_item(item_id, payload)
        if updated is None:
            return respond_error("Item not found", 404)
        return jsonify(updated)

    @bp.route("/<item_id>", methods=["DELETE"])
    def delete_item(item_id: str):
        deleted = storage.delete_item(item_id)
        if not deleted:
            return respond_error("Item not found", 404)
        return jsonify({"ok": True})

    return bp
