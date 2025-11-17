# Inventory Management System (Flask + JSONL)

A lightweight inventory management API using Flask with JSONL for storage.

## Quick Start

1. Create a virtual env and activate it.
2. Install dependencies: `python setup.sh` or `pip install -r requirements.txt`
3. Run the app: `python app.py` (listens on port 5003)
4. Run tests: `python -m pytest` or `./run_test.sh` (or `./run_test.ps1` on Windows PowerShell)

Access the minimal UI at http://localhost:5003/

## Endpoints

- POST /api/v1/items — create item
- GET /api/v1/items — list items (supports name, location, limit, offset)
- GET /api/v1/items/<item_id> — retrieve item
- PUT /api/v1/items/<item_id> — update item
- DELETE /api/v1/items/<item_id> — delete item

The app uses `data/items.jsonl` to persist items (one JSON object per line).
