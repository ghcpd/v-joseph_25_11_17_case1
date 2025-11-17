"""
API routes for inventory management.
"""
from flask import Blueprint, request, jsonify
from datetime import datetime
from inventory.storage import JSONLStorage
from inventory.models import Item
from inventory.utils import validate_item_data, validate_pagination

# Create blueprint
api_bp = Blueprint('api', __name__, url_prefix='/api/v1')

# Initialize storage (will be set by app factory)
storage = None

def init_routes(app):
    """Initialize routes with storage."""
    global storage
    storage = JSONLStorage('data/items.jsonl')

@api_bp.route('/items', methods=['POST'])
def create_item():
    """Create a new inventory item."""
    if not request.is_json:
        return jsonify({'success': False, 'message': 'Content-Type must be application/json'}), 400
    
    # Validate input
    is_valid, error_msg = validate_item_data(request.json)
    if not is_valid:
        return jsonify({'success': False, 'message': error_msg}), 400
    
    # Create item
    item = Item(
        name=request.json['name'],
        quantity=request.json['quantity'],
        location=request.json['location'],
        sku=request.json['sku']
    )
    
    # Store and return
    storage.append(item.to_dict())
    return jsonify({'success': True, 'data': item.to_dict(), 'message': 'Item created successfully'}), 201

@api_bp.route('/items', methods=['GET'])
def list_items():
    """List all inventory items with optional filtering."""
    # Parse pagination and filters
    limit, offset = validate_pagination(
        request.args.get('limit'),
        request.args.get('offset')
    )
    
    name_filter = request.args.get('name')
    location_filter = request.args.get('location')
    
    # Get all items
    items = storage.read_all()
    
    # Apply filters
    if name_filter:
        items = [item for item in items if name_filter.lower() in item['name'].lower()]
    if location_filter:
        items = [item for item in items if location_filter.lower() in item['location'].lower()]
    
    # Apply pagination
    total = len(items)
    items = items[offset:offset + limit]
    
    return jsonify({
        'success': True,
        'data': items,
        'pagination': {
            'limit': limit,
            'offset': offset,
            'total': total
        },
        'message': 'Items retrieved successfully'
    }), 200

@api_bp.route('/items/<item_id>', methods=['GET'])
def get_item(item_id):
    """Get a single inventory item by ID."""
    item = storage.read_by_id(item_id)
    
    if not item:
        return jsonify({'success': False, 'message': f'Item with ID {item_id} not found'}), 404
    
    return jsonify({'success': True, 'data': item, 'message': 'Item retrieved successfully'}), 200

@api_bp.route('/items/<item_id>', methods=['PUT'])
def update_item(item_id):
    """Update an inventory item."""
    if not request.is_json:
        return jsonify({'success': False, 'message': 'Content-Type must be application/json'}), 400
    
    # Check if item exists
    existing_item = storage.read_by_id(item_id)
    if not existing_item:
        return jsonify({'success': False, 'message': f'Item with ID {item_id} not found'}), 404
    
    # Validate input
    is_valid, error_msg = validate_item_data(request.json)
    if not is_valid:
        return jsonify({'success': False, 'message': error_msg}), 400
    
    # Update item
    updated_item = {
        'id': item_id,
        'name': request.json['name'],
        'quantity': request.json['quantity'],
        'location': request.json['location'],
        'sku': request.json['sku'],
        'created_at': existing_item['created_at'],
        'updated_at': datetime.utcnow().isoformat() + 'Z'
    }
    
    storage.update(item_id, updated_item)
    return jsonify({'success': True, 'data': updated_item, 'message': 'Item updated successfully'}), 200

@api_bp.route('/items/<item_id>', methods=['DELETE'])
def delete_item(item_id):
    """Delete an inventory item."""
    existing_item = storage.read_by_id(item_id)
    if not existing_item:
        return jsonify({'success': False, 'message': f'Item with ID {item_id} not found'}), 404
    
    storage.delete(item_id)
    return jsonify({'success': True, 'data': None, 'message': 'Item deleted successfully'}), 200

@api_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({'success': True, 'message': 'API is healthy'}), 200
