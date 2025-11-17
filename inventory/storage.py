"""
Storage layer for JSONL persistence with thread-safety and atomic writes.
"""
import json
import os
import threading
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime

class JSONLStorage:
    """Thread-safe JSONL storage with atomic write operations."""
    
    def __init__(self, file_path: str):
        self.file_path = Path(file_path)
        self.lock = threading.RLock()
        self._ensure_file_exists()
    
    def _ensure_file_exists(self):
        """Create file if it doesn't exist."""
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.file_path.exists():
            self.file_path.touch()
    
    def read_all(self) -> List[Dict[str, Any]]:
        """Read all records from JSONL file."""
        with self.lock:
            records = []
            try:
                if self.file_path.stat().st_size == 0:
                    return records
                
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line:
                            try:
                                records.append(json.loads(line))
                            except json.JSONDecodeError:
                                # Skip malformed lines
                                continue
            except FileNotFoundError:
                pass
            
            return records
    
    def read_by_id(self, item_id: str) -> Optional[Dict[str, Any]]:
        """Find a record by ID."""
        with self.lock:
            records = self.read_all()
            for record in records:
                if record.get('id') == item_id:
                    return record
            return None
    
    def write_all(self, records: List[Dict[str, Any]]):
        """Write all records to JSONL file (atomic write)."""
        with self.lock:
            # Write to temp file first
            temp_path = self.file_path.with_suffix(self.file_path.suffix + '.tmp')
            
            try:
                with open(temp_path, 'w', encoding='utf-8') as f:
                    for record in records:
                        f.write(json.dumps(record) + '\n')
                
                # Atomic rename
                if temp_path.exists():
                    temp_path.replace(self.file_path)
            except Exception as e:
                if temp_path.exists():
                    temp_path.unlink()
                raise e
    
    def append(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """Append a single record and return it."""
        with self.lock:
            # Read all, append, write all
            records = self.read_all()
            records.append(record)
            self.write_all(records)
            return record
    
    def update(self, item_id: str, updated_record: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update a record by ID."""
        with self.lock:
            records = self.read_all()
            for i, record in enumerate(records):
                if record.get('id') == item_id:
                    records[i] = updated_record
                    self.write_all(records)
                    return updated_record
            return None
    
    def delete(self, item_id: str) -> bool:
        """Delete a record by ID."""
        with self.lock:
            records = self.read_all()
            original_len = len(records)
            records = [r for r in records if r.get('id') != item_id]
            
            if len(records) < original_len:
                self.write_all(records)
                return True
            return False
    
    def filter(self, **kwargs) -> List[Dict[str, Any]]:
        """Filter records by field values."""
        with self.lock:
            records = self.read_all()
            filtered = records
            
            for key, value in kwargs.items():
                if value is not None:
                    filtered = [r for r in filtered if r.get(key) == value]
            
            return filtered
