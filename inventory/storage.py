import json
import os
import threading
import tempfile
from typing import List, Dict

lock = threading.Lock()


def _data_file(app):
    return os.path.join(app.config['DATA_PATH'], app.config['DATA_FILE'])


def read_all(app) -> List[Dict]:
    path = _data_file(app)
    items = []
    if not os.path.exists(path):
        return items

    with lock, open(path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                items.append(json.loads(line))
            except json.JSONDecodeError:
                # skip malformed
                continue
    return items


def write_all_atomic(app, items: List[Dict]):
    path = _data_file(app)
    tmp_fd, tmp_path = tempfile.mkstemp(dir=app.config['DATA_PATH'])
    try:
        with os.fdopen(tmp_fd, 'w', encoding='utf-8') as f:
            for item in items:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
        os.replace(tmp_path, path)
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


def append_item(app, item: Dict):
    path = _data_file(app)
    with lock, open(path, 'a', encoding='utf-8') as f:
        f.write(json.dumps(item, ensure_ascii=False) + "\n")


def find_item(app, item_id: str):
    for it in read_all(app):
        if it.get('id') == item_id:
            return it
    return None


def update_item(app, item_id: str, updated: Dict) -> bool:
    items = read_all(app)
    changed = False
    for i, it in enumerate(items):
        if it.get('id') == item_id:
            items[i] = {**it, **updated}
            changed = True
            break
    if changed:
        write_all_atomic(app, items)
    return changed


def delete_item(app, item_id: str) -> bool:
    items = read_all(app)
    new_items = [it for it in items if it.get('id') != item_id]
    if len(new_items) != len(items):
        write_all_atomic(app, new_items)
        return True
    return False
