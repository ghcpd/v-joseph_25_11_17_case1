"""
Utility functions for validation and error handling.
"""
from typing import Tuple, Optional, Dict, Any

def validate_item_data(data: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
    """
    Validate item data for creation/update.
    
    Returns:
        Tuple[bool, Optional[str]]: (is_valid, error_message)
    """
    if not isinstance(data, dict):
        return False, "Request body must be JSON"
    
    # Check required fields
    required_fields = ['name', 'quantity', 'location', 'sku']
    for field in required_fields:
        if field not in data:
            return False, f"Missing required field: {field}"
    
    # Validate field types
    if not isinstance(data['name'], str) or not data['name'].strip():
        return False, "Field 'name' must be a non-empty string"
    
    if not isinstance(data['quantity'], int) or data['quantity'] < 0:
        return False, "Field 'quantity' must be a non-negative integer"
    
    if not isinstance(data['location'], str) or not data['location'].strip():
        return False, "Field 'location' must be a non-empty string"
    
    if not isinstance(data['sku'], str) or not data['sku'].strip():
        return False, "Field 'sku' must be a non-empty string"
    
    return True, None

def create_response(success: bool, data: Any = None, message: str = None, status_code: int = 200) -> Dict[str, Any]:
    """Create a standardized API response."""
    response = {
        'success': success,
        'data': data,
        'message': message or ('Operation successful' if success else 'Operation failed')
    }
    return response, status_code

def validate_pagination(limit: Optional[str], offset: Optional[str]) -> Tuple[int, int]:
    """
    Validate and parse pagination parameters.
    
    Returns:
        Tuple[int, int]: (limit, offset)
    """
    try:
        limit = int(limit) if limit else 100
        offset = int(offset) if offset else 0
        
        # Enforce reasonable limits
        limit = min(max(limit, 1), 1000)
        offset = max(offset, 0)
        
        return limit, offset
    except (ValueError, TypeError):
        return 100, 0
