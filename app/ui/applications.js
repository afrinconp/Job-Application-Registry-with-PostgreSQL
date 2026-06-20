async function refreshApplications() {
  await loadBaseData();
  $('#userSelect').innerHTML = optionList(state.users, u => `${u.name} (${u.email})`);
  $('#jobSelect').innerHTML = optionList(state.jobs, j => `${j.title} · ${companyName(j.company_id)}`);
  $('#userFilter').innerHTML = '<option value="">All users</option>' + optionList(state.users, u => u.name);
  renderApplications();
}

async function fetchFilteredApplications() {
  const params = new URLSearchParams();
  if ($('#statusFilter').value) params.set('status', $('#statusFilter').value);
  if ($('#userFilter').value) params.set('user_id', $('#userFilter').value);
  if ($('#sourceFilter').value.trim()) params.set('source', $('#sourceFilter').value.trim());
  state.applications = await api(`/applications/${params.toString() ? '?' + params.toString() : ''}`);
  renderApplications();
}

function renderApplications() {
  const rows = $('#applicationRows');
  rows.innerHTML = state.applications.length ? state.applications.map(app => `
    <tr>
      <td>#${app.id}</td><td>${userName(app.user_id)}</td><td>${jobTitle(app.job_position_id)}</td><td>${statusBadge(app.status)}</td><td>${safe(app.source)}</td>
      <td><div class="row-actions"><button class="small secondary" data-edit="${app.id}">Edit</button><button class="small danger" data-delete="${app.id}">Delete</button></div></td>
    </tr>`).join('') : '<tr><td colspan="6" class="empty">No applications match the current filters.</td></tr>';
  $all('[data-delete]').forEach(btn => btn.addEventListener('click', () => removeRecord('/applications', btn.dataset.delete, refreshApplications)));
  $all('[data-edit]').forEach(btn => btn.addEventListener('click', () => editApplication(Number(btn.dataset.edit))));
}

function editApplication(id) {
  const app = findById(state.applications, id);
  openEditModal(`Edit application #${id}`, `
    <label>User<select name="user_id">${optionList(state.users, u => `${u.name} (${u.email})`, app.user_id)}</select></label>
    <label>Job position<select name="job_position_id">${optionList(state.jobs, j => `${j.title} · ${companyName(j.company_id)}`, app.job_position_id)}</select></label>
    <div class="form-grid"><label>Status<select name="status"><option value="draft">draft</option><option value="submitted">submitted</option><option value="interviewing">interviewing</option><option value="offered">offered</option><option value="rejected">rejected</option><option value="withdrawn">withdrawn</option></select></label><label>Source<input name="source" /></label></div>
    <label>Notes<textarea name="notes"></textarea></label><label>Actor<input name="actor" value="web-ui"/></label>
  `, app, async payload => { await api(`/applications/${id}`, { method: 'PUT', body: JSON.stringify(payload) }); await refreshApplications(); });
}

attachStandardForm('applicationForm', '/applications/', refreshApplications);
$('#reload').addEventListener('click', refreshApplications);
$('#applyFilters').addEventListener('click', fetchFilteredApplications);
refreshApplications().catch(error => toast(error, true));
