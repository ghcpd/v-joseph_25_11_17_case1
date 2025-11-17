# Radiant Inventory

A Flask-powered inventory management system with a modern Tailwind dashboard and JSONL persistence. Items are stored in `data/items.jsonl` so the service stays lightweight yet reliable thanks to atomic file writes and thread-safe access.

## Features

- REST API (`/api/v1/items`) for creating, listing, updating, and deleting inventory entries
- Powerful filtering & pagination (name, location, limit, offset)
- JSONL storage layer with atomic rewrites, defensive parsing, and in-memory validation
- Responsive Tailwind UI featuring gradients, glassmorphism, and realtime feedback
- Automated tests covering CRUD flows & validation

## Quick Start

```bash
./setup.sh           # creates/updates .venv and installs dependencies
python app.py        # starts the server on http://localhost:5004
```

The `PYTHON_BIN` environment variable can be used to point `setup.sh` to a specific interpreter.

## API Reference

Base URL: `http://localhost:5004/api/v1`

| Method | Path | Description |
| ------ | ---- | ----------- |
| `POST` | `/items` | Create an item. Body fields: `name` (str), `quantity` (int), `location` (str), `sku` (str). |
| `GET` | `/items` | List all items. Optional query params: `name`, `location`, `limit` (>=1, default 50), `offset` (>=0). |
| `GET` | `/items/<item_id>` | Fetch a single item by UUID. |
| `PUT` | `/items/<item_id>` | Partial update. Supply one or more of `name`, `quantity`, `location`, `sku`. |
| `DELETE` | `/items/<item_id>` | Remove an item permanently. |

Errors return `{ "error": "message" }` with an appropriate HTTP status.

## Storage Details

- Data lives in `data/items.jsonl`
- Every write acquires a process-wide lock, rewrites to a temp file, and swaps atomically
- Malformed JSON lines or incomplete records are skipped instead of crashing the service
- Timestamp fields (`created_at`, `updated_at`) are stored in ISO 8601 UTC format

## Frontend

Visit `http://localhost:5004` to experience the Tailwind dashboard. It supports live filtering, inline deletion, quick stats, and a polished aurora gradient background.

## Testing

```bash
./run_test.sh        # executes the pytest suite
```

The tests boot the Flask app with an isolated JSONL file to validate CRUD functionality, filtering, and validation paths.
