const result = document.querySelector('#result');
const template = document.querySelector('#recordTemplate');

function show(data) {
  result.textContent = typeof data === 'string' ? data : JSON.stringify(data, null, 2);
}

function formToJson(form) {
  const data = Object.fromEntries(new FormData(form).entries());
  for (const key of Object.keys(data)) {
    if (data[key] === '') data[key] = null;
    if (key.endsWith('_id') || ['company_id', 'user_id', 'job_position_id', 'application_id'].includes(key)) data[key] = Number(data[key]);
    if (['salary_min', 'salary_max'].includes(key) && data[key] !== null) data[key] = Number(data[key]);
  }
  if (data.scheduled_at) data.scheduled_at = new Date(data.scheduled_at).toISOString();
  return data;
}

async function request(path, options = {}) {
  const response = await fetch(path, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  });
  let payload;
  try { payload = await response.json(); } catch { payload = await response.text(); }
  if (!response.ok) throw payload;
  return payload;
}

async function submitForm(formId, endpoint) {
  const form = document.querySelector(`#${formId}`);
  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    try {
      const payload = formToJson(form);
      const data = await request(endpoint, { method: 'POST', body: JSON.stringify(payload) });
      show(data);
      form.reset();
      await refreshAll();
    } catch (error) { show(error); }
  });
}

function renderRecords(containerId, endpoint, records) {
  const container = document.querySelector(`#${containerId}`);
  container.innerHTML = '';
  if (!records.length) {
    container.innerHTML = '<p>No records found.</p>';
    return;
  }
  records.forEach((record) => {
    const node = template.content.cloneNode(true);
    node.querySelector('pre').textContent = JSON.stringify(record, null, 2);
    node.querySelector('.delete').addEventListener('click', async () => {
      if (!confirm(`Delete record ${record.id}? This uses soft delete.`)) return;
      try { show(await request(`${endpoint}/${record.id}?actor=web-ui`, { method: 'DELETE' })); await refreshAll(); }
      catch (error) { show(error); }
    });
    node.querySelector('.edit').addEventListener('click', async () => {
      const raw = prompt('Enter JSON fields to update, for example: {"status":"submitted","actor":"web-ui"}', JSON.stringify({ actor: 'web-ui' }, null, 2));
      if (!raw) return;
      try { show(await request(`${endpoint}/${record.id}`, { method: 'PUT', body: JSON.stringify(JSON.parse(raw)) })); await refreshAll(); }
      catch (error) { show(error); }
    });
    container.appendChild(node);
  });
}

async function loadUsers() { renderRecords('usersList', '/users', await request('/users/')); }
async function loadCompanies() { renderRecords('companiesList', '/companies', await request('/companies/')); }
async function loadJobs() {
  const title = document.querySelector('#jobSearchTitle').value;
  const qs = title ? `?title=${encodeURIComponent(title)}` : '';
  renderRecords('jobsList', '/jobs', await request(`/jobs/${qs}`));
}
async function loadApplications() {
  const status = document.querySelector('#applicationStatusFilter').value;
  const qs = status ? `?status=${encodeURIComponent(status)}` : '';
  renderRecords('applicationsList', '/applications', await request(`/applications/${qs}`));
}
async function loadInterviews() { renderRecords('interviewsList', '/interviews', await request('/interviews/')); }

async function loadAnalytics() {
  const data = await request('/analytics/');
  document.querySelector('#analyticsRaw').textContent = JSON.stringify(data, null, 2);
  const metrics = document.querySelector('#metrics');
  metrics.innerHTML = '';
  const cards = [
    ['Total applications', data.total_applications ?? 0],
    ['Total interviews', data.total_interviews ?? 0],
    ['Offer rate', `${data.offer_rate_percent ?? 0}%`],
    ['Rejection rate', `${data.rejection_rate_percent ?? 0}%`],
  ];
  cards.forEach(([label, value]) => {
    const card = document.createElement('div');
    card.className = 'metric';
    card.innerHTML = `<span>${label}</span><strong>${value}</strong>`;
    metrics.appendChild(card);
  });
}

async function refreshAll() {
  try {
    await Promise.all([loadUsers(), loadCompanies(), loadJobs(), loadApplications(), loadInterviews(), loadAnalytics()]);
  } catch (error) { show(error); }
}

document.querySelectorAll('[data-load]').forEach((button) => {
  button.addEventListener('click', () => ({ users: loadUsers, companies: loadCompanies, jobs: loadJobs, applications: loadApplications, interviews: loadInterviews }[button.dataset.load]()));
});
document.querySelector('#refreshAll').addEventListener('click', refreshAll);
submitForm('userForm', '/users/');
submitForm('companyForm', '/companies/');
submitForm('jobForm', '/jobs/');
submitForm('applicationForm', '/applications/');
submitForm('interviewForm', '/interviews/');
refreshAll();
