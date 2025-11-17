from flask import Blueprint, request, jsonify, current_app, abort
from .models import Item
from .storage import append_item, read_all, find_item, update_item, delete_item
from .utils import validate_item_payload, now_iso

bp = Blueprint('api', __name__, url_prefix='/api/v1')


@bp.route('/items', methods=['POST'])
def create_item():
    payload = request.get_json(force=True, silent=True)
    ok, err = validate_item_payload(payload)
    if not ok:
        return jsonify({'error': err}), 400

    item = Item.create(payload['name'], payload['quantity'], payload.get('location', ''), payload.get('sku', ''))
    append_item(current_app, item.to_dict())
    return jsonify(item.to_dict()), 201


@bp.route('/items', methods=['GET'])
def list_items():
    params = request.args
    name = params.get('name')
    location = params.get('location')
    try:
        limit = int(params.get('limit', 100))
        offset = int(params.get('offset', 0))
    except Exception:
        return jsonify({'error': 'invalid limit/offset'}), 400

    items = read_all(current_app)

    if name:
        items = [it for it in items if name.lower() in it.get('name','').lower()]
    if location:
        items = [it for it in items if location.lower() in it.get('location','').lower()]

    total = len(items)
    items = items[offset:offset+limit]
    return jsonify({'total': total, 'items': items})


@bp.route('/items/<item_id>', methods=['GET'])
def get_item(item_id):
    it = find_item(current_app, item_id)
    if not it:
        return jsonify({'error': 'not found'}), 404
    return jsonify(it)


@bp.route('/items/<item_id>', methods=['PUT'])
def put_item(item_id):
    it = find_item(current_app, item_id)
    if not it:
        return jsonify({'error': 'not found'}), 404

    payload = request.get_json(force=True, silent=True)
    ok, err = validate_item_payload(payload)
    if not ok:
        return jsonify({'error': err}), 400

    payload['updated_at'] = now_iso()
    success = update_item(current_app, item_id, payload)
    if not success:
        return jsonify({'error': 'update failed'}), 500
    return jsonify({'status': 'ok'})


@bp.route('/items/<item_id>', methods=['DELETE'])
def remove_item(item_id):
    success = delete_item(current_app, item_id)
    if not success:
        return jsonify({'error': 'not found'}), 404
    return jsonify({'status': 'deleted'})


@bp.route('/', methods=['GET'])
def root():
    html = '''
<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>Inventory UI</title>
  <link href="https://cdn.jsdelivr.net/npm/tailwindcss@2.2.19/dist/tailwind.min.css" rel="stylesheet">
</head>
<body class="bg-gray-100 text-gray-900">
  <div class="container mx-auto p-6">
    <h1 class="text-2xl font-bold mb-4">Inventory</h1>
    <div class="mb-6">
      <form id="createForm" class="flex gap-2">
        <input name="name" placeholder="Name" class="p-2 border rounded" required>
        <input name="quantity" placeholder="Quantity" type="number" class="p-2 border rounded" required>
        <input name="location" placeholder="Location" class="p-2 border rounded">
        <input name="sku" placeholder="SKU" class="p-2 border rounded">
        <button class="bg-blue-600 text-white px-4 py-2 rounded">Add</button>
      </form>
    </div>

    <div>
      <div id="itemsList" class="grid grid-cols-1 gap-3"></div>
    </div>
  </div>

<script>
async function listItems(){
  const res = await fetch('/api/v1/items');
  const data = await res.json();
  const el = document.getElementById('itemsList');
  el.innerHTML = '';
  data.items.forEach(it=>{
    const div = document.createElement('div');
    div.className='p-3 bg-white rounded shadow flex items-center justify-between'
    div.innerHTML = `<div style="flex:1"><div class="font-semibold">${it.name}</div><div class="text-sm text-gray-500">${it.location} • qty ${it.quantity} • sku ${it.sku}</div></div>
      <div class="flex gap-2 ml-4">
        <button class="edit-btn bg-yellow-400 px-3 py-1 rounded" data-id="${it.id}">Edit</button>
        <button class="delete-btn bg-red-500 text-white px-3 py-1 rounded" data-id="${it.id}">Delete</button>
      </div>`;
    el.appendChild(div);
  });

  // attach handlers
  document.querySelectorAll('.delete-btn').forEach(b=>b.onclick=async ()=>{
    if(!confirm('Delete this item?')) return;
    const id=b.dataset.id;
    const resp=await fetch('/api/v1/items/'+id, {method:'DELETE'});
    if(resp.ok){ listItems(); } else { alert('delete failed'); }
  });

  document.querySelectorAll('.edit-btn').forEach(b=>b.onclick=async ()=>{
    const id=b.dataset.id;
    const itemRes = await fetch('/api/v1/items/'+id);
    if(!itemRes.ok){ alert('cannot fetch item'); return; }
    const item = await itemRes.json();
    const name=prompt('Name', item.name);
    if(name===null) return;
    const quantity=prompt('Quantity', item.quantity);
    if(quantity===null) return;
    const location=prompt('Location', item.location||'');
    if(location===null) return;
    const sku=prompt('SKU', item.sku||'');
    if(sku===null) return;
    const payload={name, quantity: Number(quantity), location, sku};
    const res2 = await fetch('/api/v1/items/'+id, {method:'PUT', headers:{'content-type':'application/json'}, body:JSON.stringify(payload)});
    if(res2.ok){ listItems(); } else { const err=await res2.json(); alert(err.error || 'update failed'); }
  });
}


// create
document.getElementById('createForm').addEventListener('submit', async (ev)=>{
  ev.preventDefault();
  const fm = ev.target;
  const payload = {name: fm.name.value, quantity: Number(fm.quantity.value), location: fm.location.value, sku: fm.sku.value};
  const res = await fetch('/api/v1/items', {method:'POST', headers:{'content-type':'application/json'}, body:JSON.stringify(payload)});
  if(res.status===201){
    fm.reset();
    listItems();
  } else {
    const err = await res.json();
    alert(err.error||'failed');
  }
});

listItems();
</script>
</body>
</html>
'''
    from flask import make_response
    resp = make_response(html)
    resp.headers['Content-Type'] = 'text/html; charset=utf-8'
    return resp
