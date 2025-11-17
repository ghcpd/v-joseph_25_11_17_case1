import json

import pytest

from inventory import create_app
from inventory import storage as storage_module


@pytest.fixture(autouse=True)
def clear_storage_cache():
    storage_module.get_storage.cache_clear()
    yield
    storage_module.get_storage.cache_clear()


@pytest.fixture()
def client(tmp_path):
    data_file = tmp_path / "items.jsonl"
    app = create_app()
    app.config["TESTING"] = True
    app.config["INVENTORY_DATA_FILE"] = str(data_file)
    with app.test_client() as client:
        yield client


def create_item(client, **overrides):
    payload = {
        "name": "Flux Battery",
        "sku": "FB-01",
        "location": "Vault",
        "quantity": 10,
    }
    payload.update(overrides)
    response = client.post("/api/v1/items", data=json.dumps(payload), content_type="application/json")
    assert response.status_code == 201
    return response.get_json()


def test_create_and_list_items(client):
    created = create_item(client)

    response = client.get("/api/v1/items")
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["total"] == 1
    assert payload["items"][0]["name"] == created["name"]


def test_filters_and_pagination(client):
    create_item(client, name="Neon Drone", location="Hub")
    create_item(client, name="Solar Panel", location="Field")

    response = client.get("/api/v1/items", query_string={"name": "drone", "limit": 1})
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["total"] == 1
    assert payload["items"][0]["name"] == "Neon Drone"


def test_update_and_delete_item(client):
    created = create_item(client)
    item_id = created["id"]

    response = client.put(
        f"/api/v1/items/{item_id}",
        data=json.dumps({"quantity": 25}),
        content_type="application/json",
    )
    assert response.status_code == 200
    assert response.get_json()["quantity"] == 25

    response = client.delete(f"/api/v1/items/{item_id}")
    assert response.status_code == 204

    response = client.get(f"/api/v1/items/{item_id}")
    assert response.status_code == 404


def test_validation_errors(client):
    response = client.post("/api/v1/items", data=json.dumps({}), content_type="application/json")
    assert response.status_code == 400
    assert "error" in response.get_json()

    response = client.put("/api/v1/items/unknown", data=json.dumps({}), content_type="application/json")
    assert response.status_code == 404
