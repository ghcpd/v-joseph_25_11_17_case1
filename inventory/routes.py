from flask import Blueprint, request, jsonify, abort, render_template
from . import storage, utils, models

api_bp = Blueprint("api", __name__)


@api_bp.route("/", methods=["GET"])
def index():
    # Minimal UI
    return render_template('index.html')


@api_bp.route("/items", methods=["POST"])
def create_item():
    payload = request.get_json(force=True, silent=True)
    valid, msg = utils.validate_item(payload)
    if not valid:
        return jsonify({"error": msg}), 400

    item_id = utils.generate_id()
    ts = utils.now_iso()
    item = {
        "id": item_id,
        "name": payload["name"],
        "quantity": int(payload["quantity"]),
        "location": payload.get("location"),
        "sku": payload.get("sku"),
        "created_at": ts,
        "updated_at": ts,
    }
    storage.append_item(item)
    return jsonify(item), 201


@api_bp.route("/items", methods=["GET"])
def list_items():
    name = request.args.get("name")
    location = request.args.get("location")
    try:
        limit = int(request.args.get("limit", 100))
    except Exception:
        limit = 100
    try:
        offset = int(request.args.get("offset", 0))
    except Exception:
        offset = 0

    filters = {}
    if name:
        filters["name"] = name
    if location:
        filters["location"] = location

    data = storage.list_items(filters, limit=limit, offset=offset)
    return jsonify(data), 200


@api_bp.route("/items/<item_id>", methods=["GET"])
def get_item(item_id: str):
    item = storage.find_item(item_id)
    if not item:
        return jsonify({"error": "Not found"}), 404
    return jsonify(item), 200


@api_bp.route("/items/<item_id>", methods=["PUT"])
def update_item(item_id: str):
    payload = request.get_json(force=True, silent=True)
    if not payload:
        return jsonify({"error": "No payload provided"}), 400
    valid, msg = utils.validate_item(payload, require_all=False)
    if not valid:
        return jsonify({"error": msg}), 400

    # Ensure item exists
    current = storage.find_item(item_id)
    if not current:
        return jsonify({"error": "Not found"}), 404

    updates = {}
    if "name" in payload:
        updates["name"] = payload["name"]
    if "quantity" in payload:
        updates["quantity"] = int(payload["quantity"])
    if "location" in payload:
        updates["location"] = payload.get("location")
    if "sku" in payload:
        updates["sku"] = payload.get("sku")
    updates["updated_at"] = utils.now_iso()

    updated = storage.update_item(item_id, updates)
    if not updated:
        return jsonify({"error": "Update failed"}), 500
    return jsonify(updated), 200


@api_bp.route("/items/<item_id>", methods=["DELETE"])
def delete_item(item_id: str):
    deleted = storage.delete_item(item_id)
    if not deleted:
        return jsonify({"error": "Not found"}), 404
    return jsonify({"deleted": True}), 200
