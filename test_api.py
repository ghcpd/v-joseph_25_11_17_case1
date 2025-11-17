#!/usr/bin/env python3
"""
Comprehensive test script for Inventory Management API.
Tests all CRUD endpoints with sample data.
"""

import json
import sys
import time
from urllib import request, parse
from urllib.error import URLError

BASE_URL = "http://localhost:5001/api/v1"

def make_request(method, endpoint, data=None):
    """Make HTTP request to the API."""
    url = f"{BASE_URL}{endpoint}"
    headers = {'Content-Type': 'application/json'}
    
    try:
        if data:
            req = request.Request(url, data=json.dumps(data).encode('utf-8'), 
                                headers=headers, method=method)
        else:
            req = request.Request(url, headers=headers, method=method)
        
        with request.urlopen(req) as response:
            return response.status, json.loads(response.read().decode())
    except URLError as e:
        if hasattr(e, 'code'):
            return e.code, json.loads(e.read().decode())
        raise

def test_health():
    """Test health check endpoint."""
    print("Testing health check...")
    status, response = make_request('GET', '/health')
    assert status == 200, f"Expected 200, got {status}"
    assert response['success'] is True
    print("✓ Health check passed")

def test_create_item():
    """Test creating a new item."""
    print("\nTesting create item...")
    data = {
        'name': 'Laptop',
        'quantity': 10,
        'location': 'Warehouse A',
        'sku': 'LAPTOP-001'
    }
    status, response = make_request('POST', '/items', data)
    assert status == 201, f"Expected 201, got {status}"
    assert response['success'] is True
    item = response['data']
    assert item['name'] == 'Laptop'
    assert item['quantity'] == 10
    print(f"✓ Created item: {item['id']}")
    return item['id']

def test_create_multiple_items():
    """Create additional test items."""
    print("\nTesting create multiple items...")
    items_data = [
        {'name': 'Mouse', 'quantity': 50, 'location': 'Warehouse B', 'sku': 'MOUSE-001'},
        {'name': 'Keyboard', 'quantity': 30, 'location': 'Warehouse A', 'sku': 'KEYBOARD-001'},
        {'name': 'Monitor', 'quantity': 15, 'location': 'Warehouse C', 'sku': 'MONITOR-001'},
    ]
    
    item_ids = []
    for data in items_data:
        status, response = make_request('POST', '/items', data)
        assert status == 201, f"Expected 201, got {status}"
        item_ids.append(response['data']['id'])
        print(f"✓ Created: {data['name']}")
    
    return item_ids

def test_list_items():
    """Test listing all items."""
    print("\nTesting list items...")
    status, response = make_request('GET', '/items')
    assert status == 200, f"Expected 200, got {status}"
    assert response['success'] is True
    items = response['data']
    print(f"✓ Retrieved {len(items)} items")
    print(f"  Pagination: limit={response['pagination']['limit']}, offset={response['pagination']['offset']}, total={response['pagination']['total']}")
    return items

def test_list_with_filters():
    """Test listing items with filters."""
    print("\nTesting list with filters...")
    status, response = make_request('GET', '/items?name=Laptop')
    assert status == 200, f"Expected 200, got {status}"
    items = response['data']
    print(f"✓ Filtered by name 'Laptop': {len(items)} result(s)")
    
    status, response = make_request('GET', '/items?location=Warehouse%20A')
    assert status == 200, f"Expected 200, got {status}"
    items = response['data']
    print(f"✓ Filtered by location 'Warehouse A': {len(items)} result(s)")

def test_get_item(item_id):
    """Test getting a single item."""
    print(f"\nTesting get item {item_id}...")
    status, response = make_request('GET', f'/items/{item_id}')
    assert status == 200, f"Expected 200, got {status}"
    assert response['success'] is True
    item = response['data']
    print(f"✓ Retrieved item: {item['name']} (ID: {item['id']})")

def test_update_item(item_id):
    """Test updating an item."""
    print(f"\nTesting update item {item_id}...")
    data = {
        'name': 'Gaming Laptop Pro',
        'quantity': 20,
        'location': 'Warehouse A',
        'sku': 'LAPTOP-PRO-001'
    }
    status, response = make_request('PUT', f'/items/{item_id}', data)
    assert status == 200, f"Expected 200, got {status}"
    assert response['success'] is True
    item = response['data']
    assert item['name'] == 'Gaming Laptop Pro'
    print(f"✓ Updated item: {item['name']} with quantity {item['quantity']}")

def test_delete_item(item_id):
    """Test deleting an item."""
    print(f"\nTesting delete item {item_id}...")
    status, response = make_request('DELETE', f'/items/{item_id}')
    assert status == 200, f"Expected 200, got {status}"
    assert response['success'] is True
    print(f"✓ Deleted item {item_id}")

def test_error_cases():
    """Test error handling."""
    print("\nTesting error cases...")
    
    # Test missing required field
    print("  Testing missing required field...")
    data = {'name': 'Incomplete Item', 'quantity': 10}
    status, response = make_request('POST', '/items', data)
    assert status == 400, f"Expected 400, got {status}"
    print("  ✓ Correctly rejected incomplete data")
    
    # Test invalid quantity
    print("  Testing invalid quantity...")
    data = {'name': 'Bad Item', 'quantity': -5, 'location': 'Warehouse', 'sku': 'BAD-001'}
    status, response = make_request('POST', '/items', data)
    assert status == 400, f"Expected 400, got {status}"
    print("  ✓ Correctly rejected negative quantity")
    
    # Test non-existent item
    print("  Testing non-existent item...")
    status, response = make_request('GET', '/items/nonexistent-id')
    assert status == 404, f"Expected 404, got {status}"
    print("  ✓ Correctly returned 404 for non-existent item")

def run_all_tests():
    """Run all tests."""
    print("=" * 60)
    print("Flask Inventory Management System - API Tests")
    print("=" * 60)
    
    try:
        # Basic health check
        test_health()
        
        # Create items
        item_id_1 = test_create_item()
        other_ids = test_create_multiple_items()
        
        # List operations
        test_list_items()
        test_list_with_filters()
        
        # Get single item
        test_get_item(item_id_1)
        
        # Update item
        test_update_item(item_id_1)
        
        # Error handling
        test_error_cases()
        
        # Delete item (cleanup)
        test_delete_item(item_id_1)
        test_list_items()
        
        print("\n" + "=" * 60)
        print("✓ All tests passed!")
        print("=" * 60)
        return 0
    
    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
        return 1
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        return 1

if __name__ == "__main__":
    # Wait a moment for the server to be ready
    print("Waiting for server to be ready...")
    time.sleep(2)
    
    sys.exit(run_all_tests())
