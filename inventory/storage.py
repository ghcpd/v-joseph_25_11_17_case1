import os
import json
import tempfile
import threading
from typing import Iterator, Dict, Optional


DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(DATA_DIR, exist_ok=True)

ITEMS_FILE = os.path.join(DATA_DIR, "items.jsonl")

# Process-level lock for thread-safety inside the process
_LOCK = threading.Lock()


def read_items() -> Iterator[Dict]:
    """Yield parsed JSON objects from the JSONL file, ignoring malformed lines."""
    if not os.path.exists(ITEMS_FILE):
        return iter(())

    with open(ITEMS_FILE, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                # ignore malformed line
                continue


def write_all_items(items: Iterator[Dict]):
    # atomic write: write to temp file then replace
    dirpath = os.path.dirname(ITEMS_FILE)
    fd, tmp = tempfile.mkstemp(prefix="items-", dir=dirpath, text=True)
    os.close(fd)
    with open(tmp, "w", encoding="utf-8") as fh:
        for item in items:
            fh.write(json.dumps(item, ensure_ascii=False) + "\n")
    os.replace(tmp, ITEMS_FILE)


def append_item(item: Dict):
    with _LOCK:
        with open(ITEMS_FILE, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(item, ensure_ascii=False) + "\n")


def find_item(item_id: str) -> Optional[Dict]:
    for item in read_items():
        if item.get("id") == item_id:
            return item
    return None


def list_items(filters: Dict = None, limit: int = 100, offset: int = 0) -> Dict:
    filters = filters or {}
    result = []
    seen = 0
    for item in read_items():
        if filters.get("name"):
            if filters["name"].lower() not in item.get("name", "").lower():
                continue
        if filters.get("location"):
            if filters["location"].lower() != item.get("location", "").lower():
                continue
        if seen < offset:
            seen += 1
            continue
        result.append(item)
        if len(result) >= limit:
            break
    return {"items": result, "count": len(result)}


def update_item(item_id: str, new_data: Dict) -> Optional[Dict]:
    updated = None
    with _LOCK:
        items = list(read_items())
        for idx, item in enumerate(items):
            if item.get("id") == item_id:
                # update in-place
                item.update(new_data)
                items[idx] = item
                updated = item
                break
        if updated is not None:
            write_all_items(items)
    return updated


def delete_item(item_id: str) -> bool:
    deleted = False
    with _LOCK:
        items = list(read_items())
        new_items = []
        for item in items:
            if item.get("id") == item_id:
                deleted = True
                continue
            new_items.append(item)
        if deleted:
            write_all_items(new_items)
    return deleted
