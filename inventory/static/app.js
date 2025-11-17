const tableBody = document.getElementById('items-table');
const emptyState = document.getElementById('empty-state');
const form = document.getElementById('item-form');
const feedback = document.getElementById('form-feedback');
const statItems = document.getElementById('stat-items');
const statQuantity = document.getElementById('stat-quantity');
const syncIndicator = document.getElementById('sync-indicator');
const filterName = document.getElementById('filter-name');
const filterLocation = document.getElementById('filter-location');
const resetFilters = document.getElementById('reset-filters');

const state = {
  items: [],
  filters: {
    name: '',
    location: '',
  },
};

let debounceTimer;

const debounce = (cb, delay = 300) => {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(cb, delay);
};

const setLoading = (loading) => {
  syncIndicator.classList.toggle('hidden', !loading);
};

const showFeedback = (message, type = 'neutral') => {
  feedback.textContent = message;
  feedback.classList.remove('text-emerald-400', 'text-rose-400');
  if (type === 'success') {
    feedback.classList.add('text-emerald-400');
  } else if (type === 'error') {
    feedback.classList.add('text-rose-400');
  }
};

const renderTable = () => {
  tableBody.innerHTML = '';
  if (!state.items.length) {
    emptyState.classList.remove('hidden');
    return;
  }
  emptyState.classList.add('hidden');

  const fragment = document.createDocumentFragment();
  state.items.forEach((item) => {
    const row = document.createElement('tr');
    row.className = 'transition hover:bg-white/5';
    row.innerHTML = `
      <td class="py-4 pr-6">
        <p class="font-semibold">${item.name}</p>
        <p class="text-xs text-slate-400">${item.id}</p>
      </td>
      <td class="py-4 pr-6">${item.sku}</td>
      <td class="py-4 pr-6">${item.location}</td>
      <td class="py-4 pr-6 font-semibold">${item.quantity}</td>
      <td class="py-4 pr-6 text-slate-400">${new Date(item.updated_at).toLocaleString()}</td>
      <td class="py-4 pr-6">
        <button class="text-rose-300 hover:text-rose-200 text-sm" data-id="${item.id}">
          Delete
        </button>
      </td>
    `;
    const deleteBtn = row.querySelector('button');
    deleteBtn.addEventListener('click', () => deleteItem(item.id));
    fragment.appendChild(row);
  });

  tableBody.appendChild(fragment);
  statItems.textContent = state.items.length;
  const totalQuantity = state.items.reduce((sum, item) => sum + Number(item.quantity || 0), 0);
  statQuantity.textContent = totalQuantity.toLocaleString();
};

const fetchItems = async () => {
  setLoading(true);
  const params = new URLSearchParams({ limit: '250', offset: '0' });
  if (state.filters.name) params.append('name', state.filters.name);
  if (state.filters.location) params.append('location', state.filters.location);

  try {
    const response = await fetch(`/api/v1/items?${params.toString()}`);
    const payload = await response.json();
    if (!response.ok) {
      throw new Error(payload.error || 'Unable to fetch items');
    }
    state.items = payload.items || [];
    renderTable();
  } catch (error) {
    showFeedback(error.message, 'error');
  } finally {
    setLoading(false);
  }
};

const deleteItem = async (itemId) => {
  try {
    const response = await fetch(`/api/v1/items/${itemId}`, { method: 'DELETE' });
    if (!response.ok) {
      const payload = await response.json();
      throw new Error(payload.error || 'Unable to delete item');
    }
    showFeedback('Item deleted', 'success');
    fetchItems();
  } catch (error) {
    showFeedback(error.message, 'error');
  }
};

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const formData = new FormData(form);
  const payload = Object.fromEntries(formData.entries());
  payload.quantity = Number(payload.quantity);

  try {
    const response = await fetch('/api/v1/items', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || 'Unable to create item');
    }
    form.reset();
    showFeedback('Inventory item saved ✨', 'success');
    state.items.unshift(data);
    renderTable();
  } catch (error) {
    showFeedback(error.message, 'error');
  }
});

const filtersChanged = () => {
  state.filters.name = filterName.value.trim();
  state.filters.location = filterLocation.value.trim();
  debounce(fetchItems, 300);
};

filterName.addEventListener('input', filtersChanged);
filterLocation.addEventListener('input', filtersChanged);
resetFilters.addEventListener('click', () => {
  filterName.value = '';
  filterLocation.value = '';
  filtersChanged();
});

fetchItems();
