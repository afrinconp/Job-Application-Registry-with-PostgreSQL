const API = window.location.origin;

const state = {
  users: [], companies: [], jobs: [], applications: [], interviews: [], analytics: null
};

function $(selector, root = document) { return root.querySelector(selector); }
function $all(selector, root = document) { return Array.from(root.querySelectorAll(selector)); }

function setActiveNav() {
  const page = document.body.dataset.page || 'dashboard';
  $all('.nav a').forEach(a => a.classList.toggle('active', a.dataset.page === page));
}

function toast(message, isError = false) {
  let node = $('#toast');
  if (!node) {
    node = document.createElement('div');
    node.id = 'toast';
    node.className = 'toast';
    document.body.appendChild(node);
  }
  node.textContent = typeof message === 'string' ? message : JSON.stringify(message, null, 2);
  node.style.background = isError ? '#7a271a' : '#101828';
  node.classList.add('show');
  setTimeout(() => node.classList.remove('show'), 5200);
}

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  });
  let payload;
  try { payload = await response.json(); } catch { payload = await response.text(); }
  if (!response.ok) throw payload;
  return payload;
}

function parseForm(form) {
  const data = Object.fromEntries(new FormData(form).entries());
  for (const key of Object.keys(data)) {
    if (data[key] === '') data[key] = null;
    if (['id','company_id','user_id','job_position_id','application_id','salary_min','salary_max'].includes(key) && data[key] !== null) {
      data[key] = Number(data[key]);
    }
    if (data[key] === 'null') data[key] = null;
  }
  if (data.scheduled_at) data.scheduled_at = new Date(data.scheduled_at).toISOString();
  return data;
}

function fillForm(form, record) {
  Object.entries(record).forEach(([key, value]) => {
    const field = form.elements[key];
    if (!field) return;
    if (key === 'scheduled_at' && value) {
      field.value = new Date(value).toISOString().slice(0,16);
    } else {
      field.value = value ?? '';
    }
  });
}

function cleanPayload(payload) {
  return Object.fromEntries(Object.entries(payload).filter(([, v]) => v !== null && v !== undefined && v !== ''));
}

function statusBadge(status) {
  return `<span class="badge ${status || ''}">${status || 'n/a'}</span>`;
}

function safe(value) { return value ?? '—'; }

function optionList(records, labelFn, selectedId = null) {
  return records.map(r => `<option value="${r.id}" ${Number(selectedId) === r.id ? 'selected' : ''}>${labelFn(r)}</option>`).join('');
}

async function loadBaseData() {
  const [users, companies, jobs, applications, interviews, analytics] = await Promise.all([
    api('/users/'), api('/companies/'), api('/jobs/'), api('/applications/'), api('/interviews/'), api('/analytics/')
  ]);
  Object.assign(state, { users, companies, jobs, applications, interviews, analytics });
}

function findById(list, id) { return list.find(item => Number(item.id) === Number(id)); }
function companyName(id) { return findById(state.companies, id)?.name || `Company #${id}`; }
function userName(id) { return findById(state.users, id)?.name || `User #${id}`; }
function jobTitle(id) { const job = findById(state.jobs, id); return job ? `${job.title} · ${companyName(job.company_id)}` : `Job #${id}`; }
function applicationLabel(id) { const app = findById(state.applications, id); return app ? `Application #${app.id} · ${jobTitle(app.job_position_id)}` : `Application #${id}`; }

function attachStandardForm(formId, endpoint, afterSave) {
  const form = $(`#${formId}`);
  if (!form) return;
  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    try {
      await api(endpoint, { method: 'POST', body: JSON.stringify(cleanPayload(parseForm(form))) });
      form.reset();
      toast('Record saved successfully.');
      if (afterSave) await afterSave();
    } catch (error) { toast(error, true); }
  });
}

async function removeRecord(endpoint, id, afterDelete) {
  if (!confirm(`Delete record #${id}? Soft delete keeps traceability in the database.`)) return;
  try {
    await api(`${endpoint}/${id}?actor=web-ui`, { method: 'DELETE' });
    toast('Record deleted successfully.');
    if (afterDelete) await afterDelete();
  } catch (error) { toast(error, true); }
}

function openEditModal(title, fieldsHtml, record, onSave) {
  const modal = $('#editModal');
  $('#modalTitle').textContent = title;
  $('#modalBody').innerHTML = `<form id="editForm">${fieldsHtml}<button type="submit">Save changes</button></form>`;
  const form = $('#editForm');
  fillForm(form, record);
  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    try {
      await onSave(cleanPayload(parseForm(form)));
      modal.close();
      toast('Record updated successfully.');
    } catch (error) { toast(error, true); }
  });
  modal.showModal();
}

function buildShell() {
  setActiveNav();
  const close = $('#closeModal');
  if (close) close.addEventListener('click', () => $('#editModal').close());
}

document.addEventListener('DOMContentLoaded', buildShell);
