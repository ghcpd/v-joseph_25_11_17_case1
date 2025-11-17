#!/usr/bin/env bash
set -euo pipefail

TMP=$(mktemp)
python3 app.py >/tmp/inventory.log 2>&1 &
SERVER_PID=$!

cleanup() {
  rm -f "$TMP"
  kill "$SERVER_PID" >/dev/null 2>&1 || true
}
trap cleanup EXIT

sleep 1

post_status=$(curl -s -X POST http://127.0.0.1:5004/api/v1/items \
  -H 'Content-Type: application/json' \
  -d '{"name": "Test Widget", "sku": "TW-001", "quantity": 5, "location": "Test Lab"}' \
  -w '%{http_code}' -o "$TMP")
if [[ "$post_status" != 201 ]]; then
  cat "$TMP" >&2
  exit 1
fi
item_id=$(python3 - "$TMP" <<'PY'
import json,sys
print(json.load(open(sys.argv[1]))["id"])
PY
)

curl -s -w '\nGET list status: %{http_code}' http://127.0.0.1:5004/api/v1/items >/dev/null
curl -s -w '\nGET item status: %{http_code}' http://127.0.0.1:5004/api/v1/items/$item_id >/dev/null
put_status=$(curl -s -X PUT http://127.0.0.1:5004/api/v1/items/$item_id \
  -H 'Content-Type: application/json' -d '{"quantity": 7}' -w '%{http_code}' -o "$TMP")
if [[ "$put_status" != 200 ]]; then
  cat "$TMP" >&2
  exit 1
fi
delete_status=$(curl -s -X DELETE http://127.0.0.1:5004/api/v1/items/$item_id \
  -w '%{http_code}' -o "$TMP")
if [[ "$delete_status" != 200 ]]; then
  cat "$TMP" >&2
  exit 1
fi
