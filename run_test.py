#!/usr/bin/env python3
"""
Comprehensive test and demo script for Inventory Management System.
This script demonstrates all API endpoints and populates the system with sample data.
"""

import json
import sys
import time
from urllib import request, parse
from urllib.error import URLError, HTTPError

BASE_URL = "http://localhost:5001/api/v1"
TEST_TIMEOUT = 2  # seconds

class Colors:
    """ANSI color codes for terminal output"""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_status(message, status='info'):
    """Print a status message with color"""
    if status == 'success':
        print(f"{Colors.GREEN}✓{Colors.END} {message}")
    elif status == 'error':
        print(f"{Colors.RED}✗{Colors.END} {message}")
    elif status == 'warning':
        print(f"{Colors.YELLOW}⚠{Colors.END} {message}")
    else:
        print(f"{Colors.BLUE}ℹ{Colors.END} {message}")

def make_request(method, endpoint, data=None):
    """Make HTTP request to the API"""
    url = f"{BASE_URL}{endpoint}"
    headers = {'Content-Type': 'application/json'}
    
    try:
        if data:
            req = request.Request(url, data=json.dumps(data).encode('utf-8'), 
                                headers=headers, method=method)
        else:
            req = request.Request(url, headers=headers, method=method)
        
        with request.urlopen(req, timeout=TEST_TIMEOUT) as response:
            return response.status, json.loads(response.read().decode())
    except HTTPError as e:
        return e.code, json.loads(e.read().decode())
    except URLError as e:
        raise ConnectionError(f"Failed to connect to {url}: {e}")

def test_health_check():
    """Test API health check"""
    print(f"\n{Colors.BOLD}Test 1: Health Check{Colors.END}")
    try:
        status, response = make_request('GET', '/health')
        if status == 200 and response.get('success'):
            print_status(f"API is healthy (Status: {status})", 'success')
            return True
    except Exception as e:
        print_status(f"Health check failed: {e}", 'error')
        return False

def test_create_items():
    """Test creating inventory items"""
    print(f"\n{Colors.BOLD}Test 2: Create Items{Colors.END}")
    
    sample_items = [
        {
            'name': 'Dell XPS 15 Laptop',
            'quantity': 12,
            'location': 'Warehouse A - Row 3',
            'sku': 'DELL-XPS-15-001'
        },
        {
            'name': 'Logitech MX Master 3 Mouse',
            'quantity': 45,
            'location': 'Warehouse A - Row 1',
            'sku': 'LOG-MX3-001'
        },
        {
            'name': 'USB Type-C Cable (1m)',
            'quantity': 250,
            'location': 'Warehouse B - Row 2',
            'sku': 'CABLE-USB-C-1M'
        },
        {
            'name': 'LG 27\" 4K Monitor',
            'quantity': 8,
            'location': 'Warehouse A - Row 2',
            'sku': 'LG-27-4K-001'
        },
        {
            'name': 'Corsair Mechanical Keyboard RGB',
            'quantity': 28,
            'location': 'Warehouse C - Row 1',
            'sku': 'CORSAIR-KB-RGB'
        },
        {
            'name': 'Samsung Portable SSD 1TB',
            'quantity': 35,
            'location': 'Warehouse B - Row 3',
            'sku': 'SAMSUNG-SSD-1TB'
        },
    ]
    
    created_ids = []
    for item in sample_items:
        try:
            status, response = make_request('POST', '/items', item)
            if status == 201:
                created_ids.append(response['data']['id'])
                print_status(f"Created: {item['name']} (ID: {response['data']['id'][:8]}...)", 'success')
            else:
                print_status(f"Failed to create {item['name']}: {response.get('message')}", 'error')
        except Exception as e:
            print_status(f"Error creating {item['name']}: {e}", 'error')
    
    return created_ids

def test_list_items():
    """Test listing inventory items"""
    print(f"\n{Colors.BOLD}Test 3: List Items{Colors.END}")
    try:
        status, response = make_request('GET', '/items')
        if status == 200:
            items = response['data']
            pagination = response.get('pagination', {})
            print_status(f"Retrieved {len(items)} items (Total: {pagination.get('total')})", 'success')
            
            # Display summary
            total_qty = sum(item['quantity'] for item in items)
            locations = set(item['location'] for item in items)
            print(f"  Total quantity in stock: {total_qty}")
            print(f"  Unique locations: {len(locations)}")
            
            return True
    except Exception as e:
        print_status(f"Failed to list items: {e}", 'error')
        return False

def test_list_with_filters():
    """Test listing with filters"""
    print(f"\n{Colors.BOLD}Test 4: List with Filters{Colors.END}")
    try:
        # Filter by name
        status, response = make_request('GET', '/items?name=Laptop')
        if status == 200:
            print_status(f"Filter by 'Laptop': {len(response['data'])} result(s)", 'success')
        
        # Filter by location
        status, response = make_request('GET', '/items?location=Warehouse%20A')
        if status == 200:
            print_status(f"Filter by 'Warehouse A': {len(response['data'])} result(s)", 'success')
        
        # Test pagination
        status, response = make_request('GET', '/items?limit=3&offset=0')
        if status == 200:
            print_status(f"Pagination (limit=3): Retrieved {len(response['data'])} items", 'success')
        
        return True
    except Exception as e:
        print_status(f"Filter test failed: {e}", 'error')
        return False

def test_get_single_item(item_id):
    """Test getting a single item"""
    print(f"\n{Colors.BOLD}Test 5: Get Single Item{Colors.END}")
    try:
        status, response = make_request('GET', f'/items/{item_id}')
        if status == 200:
            item = response['data']
            print_status(f"Retrieved: {item['name']} (Qty: {item['quantity']}, SKU: {item['sku']})", 'success')
            return True
    except Exception as e:
        print_status(f"Failed to retrieve item: {e}", 'error')
        return False

def test_update_item(item_id):
    """Test updating an item"""
    print(f"\n{Colors.BOLD}Test 6: Update Item{Colors.END}")
    try:
        update_data = {
            'name': 'Dell XPS 15 Laptop (Updated)',
            'quantity': 15,
            'location': 'Warehouse A - Row 3',
            'sku': 'DELL-XPS-15-001'
        }
        status, response = make_request('PUT', f'/items/{item_id}', update_data)
        if status == 200:
            print_status(f"Updated: {response['data']['name']} (New qty: {response['data']['quantity']})", 'success')
            return True
    except Exception as e:
        print_status(f"Failed to update item: {e}", 'error')
        return False

def test_error_handling():
    """Test error handling"""
    print(f"\n{Colors.BOLD}Test 7: Error Handling{Colors.END}")
    
    tests_passed = 0
    
    # Test missing required field
    try:
        status, response = make_request('POST', '/items', {'name': 'Incomplete'})
        if status == 400:
            print_status("Correctly rejected incomplete data", 'success')
            tests_passed += 1
    except Exception as e:
        print_status(f"Error validation failed: {e}", 'error')
    
    # Test invalid quantity
    try:
        status, response = make_request('POST', '/items', {
            'name': 'Test', 'quantity': -5, 'location': 'Warehouse', 'sku': 'TEST'
        })
        if status == 400:
            print_status("Correctly rejected negative quantity", 'success')
            tests_passed += 1
    except Exception as e:
        print_status(f"Validation failed: {e}", 'error')
    
    # Test non-existent item
    try:
        status, response = make_request('GET', '/items/nonexistent-id')
        if status == 404:
            print_status("Correctly returned 404 for non-existent item", 'success')
            tests_passed += 1
    except Exception as e:
        print_status(f"404 test failed: {e}", 'error')
    
    return tests_passed == 3

def test_delete_item(item_id):
    """Test deleting an item"""
    print(f"\n{Colors.BOLD}Test 8: Delete Item{Colors.END}")
    try:
        status, response = make_request('DELETE', f'/items/{item_id}')
        if status == 200:
            print_status(f"Successfully deleted item (ID: {item_id[:8]}...)", 'success')
            return True
    except Exception as e:
        print_status(f"Failed to delete item: {e}", 'error')
        return False

def run_all_tests():
    """Run all tests"""
    print("=" * 70)
    print(f"{Colors.BOLD}{Colors.BLUE}Flask Inventory Management System - API Tests & Demo{Colors.END}")
    print("=" * 70)
    
    results = []
    
    try:
        # Wait for server to be ready
        print("\nWaiting for server connection...")
        time.sleep(1)
        
        # Test health
        results.append(("Health Check", test_health_check()))
        
        # Create items
        item_ids = test_create_items()
        results.append(("Create Items", len(item_ids) > 0))
        
        # List items
        results.append(("List Items", test_list_items()))
        
        # Filter items
        results.append(("Filter Items", test_list_with_filters()))
        
        # Get single item
        if item_ids:
            results.append(("Get Single Item", test_get_single_item(item_ids[0])))
            
            # Update item
            results.append(("Update Item", test_update_item(item_ids[0])))
        
        # Error handling
        results.append(("Error Handling", test_error_handling()))
        
        # Delete item (use the first created item for cleanup)
        if item_ids:
            results.append(("Delete Item", test_delete_item(item_ids[0])))
        
        # Final summary
        print("\n" + "=" * 70)
        print(f"{Colors.BOLD}Test Summary{Colors.END}")
        print("=" * 70)
        
        passed = sum(1 for _, result in results if result)
        total = len(results)
        
        for test_name, result in results:
            status = "PASS" if result else "FAIL"
            color = Colors.GREEN if result else Colors.RED
            print(f"{color}[{status}]{Colors.END} {test_name}")
        
        print("=" * 70)
        print(f"\n{Colors.BOLD}Results: {passed}/{total} tests passed{Colors.END}\n")
        
        if passed == total:
            print_status("All tests passed successfully!", 'success')
            print("\nThe API is ready to use:")
            print(f"  • Web UI: http://localhost:5001")
            print(f"  • API: http://localhost:5001/api/v1")
            return 0
        else:
            print_status(f"{total - passed} test(s) failed", 'error')
            return 1
    
    except ConnectionError as e:
        print_status(f"Connection Error: {e}", 'error')
        print("\nMake sure the Flask server is running:")
        print("  python app.py")
        return 1
    except Exception as e:
        print_status(f"Unexpected error: {e}", 'error')
        return 1

if __name__ == "__main__":
    sys.exit(run_all_tests())
