# Inventory Management System

A modern, feature-rich **Flask-based Inventory Management System** with JSONL persistence, RESTful API, and a beautifully designed web UI built with Tailwind CSS.

![Status Badge](https://img.shields.io/badge/status-active-success)
![Python Version](https://img.shields.io/badge/python-3.7%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## Features

✨ **Modern Web UI**
- Responsive dashboard with real-time updates
- Beautiful Tailwind CSS design with smooth animations
- Interactive modal for creating and editing items
- Advanced filtering and search capabilities
- Statistics cards showing total items, quantity, and locations

🔧 **Robust API**
- RESTful API with CRUD operations
- Thread-safe JSONL storage with atomic writes
- Comprehensive error handling and validation
- Pagination and filtering support
- CORS-ready for frontend integration

💾 **Reliable Storage**
- JSONL format for human-readable persistence
- Atomic write operations for data integrity
- Thread-safe operations with RLock
- Graceful handling of malformed data lines
- Automatic file creation and directory setup

📊 **Item Management**
- Create, read, update, and delete inventory items
- Track item quantity, location, SKU, and timestamps
- Filter items by name or location
- Pagination support for large datasets
- Real-time inventory statistics

## Quick Start

### 1. **Setup Environment**

**Windows:**
```bash
setup.bat
```

**Linux/Mac:**
```bash
bash setup.sh
```

Or manually:
```bash
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### 2. **Start the Server**

```bash
python app.py
```

The server will start on `http://localhost:5001`

### 3. **Run Tests & Demo**

**Windows:**
```bash
run_test.bat
```

**Linux/Mac:**
```bash
bash run_test.sh
```

Or directly:
```bash
python run_test.py
```

## Project Structure

```
inventory-management-system/
├── app.py                  # Main entry point (runs Flask on port 5001)
├── requirements.txt        # Python dependencies
├── setup.bat              # Setup script for Windows
├── setup.sh               # Setup script for Unix/Linux
├── run_test.py            # Comprehensive test suite
├── run_test.bat           # Test script for Windows
├── run_test.sh            # Test script for Unix/Linux
│
├── inventory/             # Main application package
│   ├── __init__.py        # Flask app factory
│   ├── routes.py          # API endpoints
│   ├── models.py          # Data models
│   ├── storage.py         # JSONL storage layer
│   └── utils.py           # Utility functions
│
├── templates/             # HTML templates
│   └── index.html         # Main UI (Tailwind CSS + Alpine.js)
│
├── static/                # Static assets (CSS, JS, images)
│
└── data/                  # Data directory
    └── items.jsonl        # JSONL database
```

## API Endpoints

All endpoints are prefixed with `/api/v1`

### **Create Item**
```http
POST /api/v1/items
Content-Type: application/json

{
  "name": "Dell XPS 15 Laptop",
  "quantity": 12,
  "location": "Warehouse A",
  "sku": "DELL-XPS-15-001"
}
```
**Response:** `201 Created`

### **List Items**
```http
GET /api/v1/items?limit=100&offset=0&name=laptop&location=Warehouse
```

**Query Parameters:**
- `limit` (int, optional): Items per page (default: 100, max: 1000)
- `offset` (int, optional): Pagination offset (default: 0)
- `name` (string, optional): Filter by item name (case-insensitive)
- `location` (string, optional): Filter by location (case-insensitive)

**Response:** `200 OK`
```json
{
  "success": true,
  "data": [
    {
      "id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
      "name": "Dell XPS 15 Laptop",
      "quantity": 12,
      "location": "Warehouse A",
      "sku": "DELL-XPS-15-001",
      "created_at": "2025-11-17T13:52:00Z",
      "updated_at": "2025-11-17T13:52:00Z"
    }
  ],
  "pagination": {
    "limit": 100,
    "offset": 0,
    "total": 1
  }
}
```

### **Get Single Item**
```http
GET /api/v1/items/{item_id}
```

**Response:** `200 OK`
```json
{
  "success": true,
  "data": {
    "id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
    "name": "Dell XPS 15 Laptop",
    "quantity": 12,
    "location": "Warehouse A",
    "sku": "DELL-XPS-15-001",
    "created_at": "2025-11-17T13:52:00Z",
    "updated_at": "2025-11-17T13:52:00Z"
  }
}
```

### **Update Item**
```http
PUT /api/v1/items/{item_id}
Content-Type: application/json

{
  "name": "Dell XPS 15 Laptop",
  "quantity": 15,
  "location": "Warehouse A",
  "sku": "DELL-XPS-15-001"
}
```

**Response:** `200 OK`

### **Delete Item**
```http
DELETE /api/v1/items/{item_id}
```

**Response:** `200 OK`

### **Health Check**
```http
GET /api/v1/health
```

**Response:** `200 OK`
```json
{
  "success": true,
  "message": "API is healthy"
}
```

## Data Model

Each inventory item has the following schema:

```python
{
  "id": "uuid-string",           # Unique identifier (auto-generated)
  "name": "string",              # Item name (required)
  "quantity": "int",             # Stock quantity (required, >= 0)
  "location": "string",          # Storage location (required)
  "sku": "string",               # Stock Keeping Unit (required)
  "created_at": "ISO8601",       # Creation timestamp (auto-generated)
  "updated_at": "ISO8601"        # Last update timestamp (auto-updated)
}
```

## Error Handling

The API returns appropriate HTTP status codes and error messages:

| Status | Meaning | Example |
|--------|---------|---------|
| 200 | OK | GET, PUT, DELETE successful |
| 201 | Created | POST successful |
| 400 | Bad Request | Invalid input data |
| 404 | Not Found | Item ID doesn't exist |
| 500 | Server Error | Internal server error |

**Error Response Format:**
```json
{
  "success": false,
  "message": "Field 'quantity' must be a non-negative integer",
  "data": null
}
```

## Input Validation

All item data is validated:

- **name**: Required, non-empty string
- **quantity**: Required, non-negative integer
- **location**: Required, non-empty string
- **sku**: Required, non-empty string

Example validation error:
```json
{
  "success": false,
  "message": "Missing required field: quantity"
}
```

## Storage

The system uses **JSONL** (JSON Lines) format for persistence:

Each line in `data/items.jsonl` is a valid JSON object:

```jsonl
{"id":"abc123","name":"Laptop","quantity":10,"location":"Warehouse A","sku":"LAP-001","created_at":"2025-11-17T13:52:00Z","updated_at":"2025-11-17T13:52:00Z"}
{"id":"def456","name":"Mouse","quantity":50,"location":"Warehouse B","sku":"MOU-001","created_at":"2025-11-17T13:52:05Z","updated_at":"2025-11-17T13:52:05Z"}
```

**Benefits:**
- ✅ Human-readable format
- ✅ Easy to inspect and debug
- ✅ Atomic writes prevent corruption
- ✅ Thread-safe operations with locking
- ✅ Graceful handling of malformed lines
- ✅ No database setup required

## Development

### Running in Development Mode

To enable debug mode and auto-reload:

```python
# In app.py, change:
app.run(host="0.0.0.0", port=5001, debug=False)
# To:
app.run(host="0.0.0.0", port=5001, debug=True)
```

### Adding New Features

1. **New API Endpoint**: Add to `inventory/routes.py`
2. **New Validation**: Add to `inventory/utils.py`
3. **New Field**: Update `inventory/models.py` and storage layer

### Testing

Run the comprehensive test suite:

```bash
python run_test.py
```

This will:
- Test API health check
- Create sample inventory items
- List and filter items
- Retrieve individual items
- Update items
- Test error handling
- Delete items
- Verify data persistence

## Performance

- **Read Performance**: O(n) - reads all items into memory
- **Write Performance**: O(n) - rewrites entire file (acceptable for small datasets)
- **Thread Safety**: RLock ensures concurrent access safety
- **Scalability**: Suitable for up to ~10,000 items; consider database for larger datasets

For high-volume systems, upgrade to:
- PostgreSQL / MySQL
- MongoDB
- SQLite

## Security Notes

- Validate all inputs (already implemented)
- Use HTTPS in production (configure Flask with SSL)
- Implement authentication (add JWT or OAuth2)
- Rate limiting (use Flask-Limiter)
- CORS configuration (use Flask-CORS)

## Troubleshooting

### Port 5001 already in use
```bash
# Windows: Find and kill process on port 5001
netstat -ano | findstr :5001
taskkill /PID <PID> /F

# Linux/Mac:
lsof -i :5001
kill -9 <PID>
```

### Virtual environment issues
```bash
# Deactivate current env
deactivate

# Remove venv
rm -rf .venv

# Recreate
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Data corruption
```bash
# Backup corrupted file
cp data/items.jsonl data/items.jsonl.backup

# Clear and start fresh
echo "" > data/items.jsonl
```

## API Usage Examples

### Using cURL

```bash
# Create item
curl -X POST http://localhost:5001/api/v1/items \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Wireless Mouse",
    "quantity": 45,
    "location": "Warehouse A",
    "sku": "MOUSE-001"
  }'

# List items
curl http://localhost:5001/api/v1/items

# Get single item
curl http://localhost:5001/api/v1/items/{item_id}

# Update item
curl -X PUT http://localhost:5001/api/v1/items/{item_id} \
  -H "Content-Type: application/json" \
  -d '{"name":"Updated Name","quantity":50,"location":"Warehouse B","sku":"NEW-SKU"}'

# Delete item
curl -X DELETE http://localhost:5001/api/v1/items/{item_id}
```

### Using Python

```python
import requests
import json

BASE_URL = "http://localhost:5001/api/v1"

# Create item
response = requests.post(f"{BASE_URL}/items", json={
    "name": "Laptop",
    "quantity": 10,
    "location": "Warehouse A",
    "sku": "LAP-001"
})
print(response.json())

# List items
response = requests.get(f"{BASE_URL}/items")
print(response.json())

# Get item
item_id = "..."  # from creation response
response = requests.get(f"{BASE_URL}/items/{item_id}")
print(response.json())

# Update item
response = requests.put(f"{BASE_URL}/items/{item_id}", json={
    "name": "Updated Laptop",
    "quantity": 15,
    "location": "Warehouse B",
    "sku": "LAP-001"
})
print(response.json())

# Delete item
response = requests.delete(f"{BASE_URL}/items/{item_id}")
print(response.json())
```

### Using JavaScript/Fetch

```javascript
const BASE_URL = "http://localhost:5001/api/v1";

// Create item
fetch(`${BASE_URL}/items`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    name: "Keyboard",
    quantity: 25,
    location: "Warehouse C",
    sku: "KEY-001"
  })
})
.then(r => r.json())
.then(console.log);

// List items
fetch(`${BASE_URL}/items`)
  .then(r => r.json())
  .then(console.log);

// Update item
fetch(`${BASE_URL}/items/{item_id}`, {
  method: "PUT",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    name: "Updated Keyboard",
    quantity: 30,
    location: "Warehouse D",
    sku: "KEY-001"
  })
})
.then(r => r.json())
.then(console.log);

// Delete item
fetch(`${BASE_URL}/items/{item_id}`, { method: "DELETE" })
  .then(r => r.json())
  .then(console.log);
```

## Tech Stack

- **Backend**: Flask 2.3.3
- **Storage**: JSONL with atomic writes
- **Frontend**: HTML5, Tailwind CSS, Alpine.js
- **Language**: Python 3.7+
- **Protocol**: HTTP/REST

## License

MIT License - Feel free to use, modify, and distribute.

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## Support

For issues or questions:
- Check the Troubleshooting section
- Review the API documentation
- Check the test suite for examples

## Changelog

### v1.0.0 (2025-11-17)
- Initial release
- Full CRUD API
- Modern web UI
- JSONL storage with thread safety
- Comprehensive test suite
- Documentation

---

**Made with ❤️ for inventory management**
