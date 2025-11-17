from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from threading import Lock
from typing import Any, Dict, Iterable, List, Optional

from .models import Item
from .utils import current_timestamp


class JSONLStorage:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.touch(exist_ok=True)
        self.lock = Lock()

    def _read_all(self) -> List[Dict[str, Any]]:
        items: List[Dict[str, Any]] = []
        with self.path.open("r", encoding="utf-8") as fh:
            for line in fh:
                content = line.strip()
                if not content:
                    continue
                try:
                    record = json.loads(content)
                except json.JSONDecodeError:
                    continue
                if not isinstance(record, dict):
                    continue
                items.append(record)
        return items

    def _write_all(self, records: Iterable[Dict[str, Any]]) -> None:
        temp_fd, temp_path = tempfile.mkstemp(dir=str(self.path.parent))
        with os.fdopen(temp_fd, "w", encoding="utf-8") as fh:
            for record in records:
                json.dump(record, fh, ensure_ascii=False)
                fh.write("\n")
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(temp_path, self.path)

    def list_items(
        self,
        filters: Dict[str, Any],
        limit: int,
        offset: int,
    ) -> List[Dict[str, Any]]:
        with self.lock:
            items = self._read_all()
        filtered = []
        for record in items:
            matches = True
            for key, value in filters.items():
                candidate = record.get(key, "")
                if not isinstance(candidate, str):
                    candidate = str(candidate)
                if value.lower() not in candidate.lower():
                    matches = False
                    break
            if matches:
                filtered.append(record)
        return filtered[offset : offset + limit]

    def get_item(self, item_id: str) -> Optional[Dict[str, Any]]:
        with self.lock:
            for record in self._read_all():
                if record.get("id") == item_id:
                    return record
        return None

    def create_item(self, item: Item) -> Dict[str, Any]:
        with self.lock:
            records = self._read_all()
            records.append(item.to_dict())
            self._write_all(records)
        return item.to_dict()

    def update_item(self, item_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        with self.lock:
            records = self._read_all()
            changed = False
            for idx, record in enumerate(records):
                if record.get("id") != item_id:
                    continue
                record.update(updates)
                record["updated_at"] = current_timestamp()
                records[idx] = record
                changed = True
                break
            if not changed:
                return None
            self._write_all(records)
            return records[idx]

    def delete_item(self, item_id: str) -> bool:
        with self.lock:
            records = self._read_all()
            new_records = [record for record in records if record.get("id") != item_id]
            if len(new_records) == len(records):
                return False
            self._write_all(new_records)
        return True
