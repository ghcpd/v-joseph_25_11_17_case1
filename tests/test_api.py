import json
import pytest
from inventory import create_app


@pytest.fixture
def client():
    app = create_app()
    app.testing = True
    with app.test_client() as client:
        yield client


def test_create_and_get_item(client):
    # Create
    r = client.post('/api/v1/items', json={'name': 'Widget', 'quantity': 10, 'location': 'A1'})
    assert r.status_code == 201
    data = r.get_json()
    assert 'id' in data

    item_id = data['id']
    # Get
    r2 = client.get(f'/api/v1/items/{item_id}')
    assert r2.status_code == 200
    data2 = r2.get_json()
    assert data2['name'] == 'Widget'


def test_list_items(client):
    # Add another
    client.post('/api/v1/items', json={'name': 'Gadget', 'quantity': 5, 'location': 'B2'})
    r = client.get('/api/v1/items')
    assert r.status_code == 200
    data = r.get_json()
    assert 'items' in data


def test_update_item(client):
    r = client.post('/api/v1/items', json={'name': 'Modify', 'quantity': 1})
    item_id = r.get_json()['id']
    r2 = client.put(f'/api/v1/items/{item_id}', json={'quantity': 9})
    assert r2.status_code == 200
    updated = r2.get_json()
    assert updated['quantity'] == 9


def test_delete_item(client):
    r = client.post('/api/v1/items', json={'name': 'ToDelete', 'quantity': 2})
    item_id = r.get_json()['id']
    r2 = client.delete(f'/api/v1/items/{item_id}')
    assert r2.status_code == 200
    r3 = client.get(f'/api/v1/items/{item_id}')
    assert r3.status_code == 404
