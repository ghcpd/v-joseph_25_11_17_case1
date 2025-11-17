"""Thread-safe JSONL storage helpers for inventory items."""

from __future__ import annotations

import json
import os
import tempfile
from functools import lru_cache
from pathlib import Path
from threading import Lock
from typing import List, Optional

from .models import Item


class JSONLStorage:
    """Simple JSONL-based storage with atomic writes."""

    def __init__(self, file_path: str):
        self.file_path = Path(file_path)
        self._lock = Lock()
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        self.file_path.touch(exist_ok=True)

    def list_items(self) -> List[Item]:
        with self._lock:
            return self._read_items()

    def get_item(self, item_id: str) -> Optional[Item]:
        with self._lock:
            for item in self._read_items():
                if item.id == item_id:
                    return item
        return None

    def add_item(self, item: Item) -> Item:
        with self._lock:
            items = self._read_items()
            items.append(item)
            self._write_items(items)
        return item

    def update_item(self, item: Item) -> Item:
        with self._lock:
            items = self._read_items()
            for index, existing in enumerate(items):
                if existing.id == item.id:
                    items[index] = item
                    self._write_items(items)
                    return item
        raise KeyError(f"Item {item.id} not found")

    def delete_item(self, item_id: str) -> bool:
        with self._lock:
            items = self._read_items()
            new_items = [item for item in items if item.id != item_id]
            if len(new_items) == len(items):
                return False
            self._write_items(new_items)
        return True

    def _read_items(self) -> List[Item]:
        items: List[Item] = []
        with self.file_path.open("r", encoding="utf-8") as handle:
            for line in handle:
                stripped = line.strip()
                if not stripped:
                    continue
                try:
                    record = json.loads(stripped)
                except json.JSONDecodeError:
                    # Skip malformed lines gracefully
                    continue
                try:
                    items.append(Item.from_dict(record))
                except TypeError:
                    continue
        return items

    def _write_items(self, items: List[Item]) -> None:
        serialized = [item.to_dict() if isinstance(item, Item) else item for item in items]
        fd, temp_path = tempfile.mkstemp(dir=str(self.file_path.parent), prefix="items_", suffix=".jsonl")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as tmp_file:
                for record in serialized:
                    tmp_file.write(json.dumps(record, ensure_ascii=False))
                    tmp_file.write("\n")
            os.replace(temp_path, self.file_path)
        finally:
            if os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except FileNotFoundError:
                    pass


BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DATA_FILE = BASE_DIR / "data" / "items.jsonl"


@lru_cache(maxsize=1)
def get_storage(file_path: Optional[str] = None) -> JSONLStorage:
    target_path = Path(file_path) if file_path else DEFAULT_DATA_FILE
    return JSONLStorage(str(target_path))
