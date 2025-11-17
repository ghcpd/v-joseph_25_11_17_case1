# Inventory Studio

A Flask-based inventory management microservice with JSONL persistence, a responsive Tailwind dashboard, and a curated CLI experience.

## Quick start

1. Install dependencies (use the provided `.venv` if available):
   ```bash
   ./setup.sh
   ```
2. Launch the server:
   ```bash
   python app.py
   ```
3. Visit `http://localhost:5004` to explore the dashboard or power the API.

## API Reference

All endpoints live under `/api/v1/items`.

- `POST /api/v1/items` — Create an item:
  ```json
  {
    "name": "Widget",
    "sku": "WD-100",
    "quantity": 10,
    "location": "Warehouse A"
  }
  ```
- `GET /api/v1/items` — List items (supports `name`, `location`, `limit`, `offset`).
- `GET /api/v1/items/<item_id>` — Fetch a single item.
- `PUT /api/v1/items/<item_id>` — Update any of `name`, `sku`, `quantity`, or `location`.
- `DELETE /api/v1/items/<item_id>` — Remove an item.

## Projects Files

| File | Purpose |
| --- | --- |
| `app.py` | Entry point that boots Flask on port `5004`. |
| `inventory/` | Internal package with storage, models, routes, and helpers. |
| `data/items.jsonl` | JSONL-backed persistence layer with thread-safe atomic writes. |
| `templates/index.html` | Tailwind-powered dashboard for visual monitoring. |
| `setup.sh` | Bootstraps the Python environment. |
| `run_test.sh` | Runs a quick end-to-end validation of the API stack. |

## Testing & Validation

1. Launch `run_test.sh` to start the server in the background, run CRUD against the API, and clean up automatically.
2. Monitor the console for HTTP 200/201 responses and success messages.

## Notes

- Storage is safe thanks to atomic writes and a shared lock.
- User inputs are validated for emptiness, quantity bounds, and JSON structure.
- The dashboard auto-refreshes every 45 seconds and provides graceful empty states.
