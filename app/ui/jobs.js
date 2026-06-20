async function refreshJobsPage() {
  await loadBaseData();
  $('#companySelect').innerHTML = optionList(state.companies, c => `${c.name} · ${c.country}`);
  $('#companyFilter').innerHTML = '<option value="">All companies</option>' + optionList(state.companies, c => c.name);
  renderCompanies(); renderJobs();
}
function renderCompanies() {
  $('#companyRows').innerHTML = state.companies.length ? state.companies.map(c => `<tr><td>#${c.id}</td><td>${c.name}</td><td>${c.industry}</td><td>${c.country}</td><td><div class="row-actions"><button class="small secondary" data-edit-company="${c.id}">Edit</button><button class="small danger" data-delete-company="${c.id}">Delete</button></div></td></tr>`).join('') : '<tr><td colspan="5" class="empty">No companies yet.</td></tr>';
  $all('[data-delete-company]').forEach(b => b.addEventListener('click', () => removeRecord('/companies', b.dataset.deleteCompany, refreshJobsPage)));
  $all('[data-edit-company]').forEach(b => b.addEventListener('click', () => editCompany(Number(b.dataset.editCompany))));
}
function renderJobs() {
  $('#jobRows').innerHTML = state.jobs.length ? state.jobs.map(j => `<tr><td>#${j.id}</td><td>${j.title}</td><td>${companyName(j.company_id)}</td><td>${j.location}</td><td>${safe(j.salary_min)} - ${safe(j.salary_max)}</td><td><div class="row-actions"><button class="small secondary" data-edit-job="${j.id}">Edit</button><button class="small danger" data-delete-job="${j.id}">Delete</button></div></td></tr>`).join('') : '<tr><td colspan="6" class="empty">No jobs match your filters.</td></tr>';
  $all('[data-delete-job]').forEach(b => b.addEventListener('click', () => removeRecord('/jobs', b.dataset.deleteJob, refreshJobsPage)));
  $all('[data-edit-job]').forEach(b => b.addEventListener('click', () => editJob(Number(b.dataset.editJob))));
}
async function filterJobs() {
  const p = new URLSearchParams();
  if ($('#titleFilter').value.trim()) p.set('title', $('#titleFilter').value.trim());
  if ($('#locationFilter').value.trim()) p.set('location', $('#locationFilter').value.trim());
  if ($('#companyFilter').value) p.set('company_id', $('#companyFilter').value);
  state.jobs = await api(`/jobs/${p.toString() ? '?' + p.toString() : ''}`); renderJobs();
}
function editCompany(id) {
  const c = findById(state.companies, id);
  openEditModal(`Edit company #${id}`, `<label>Name<input name="name"/></label><label>Industry<input name="industry"/></label><label>Country<input name="country"/></label><label>Actor<input name="actor" value="web-ui"/></label>`, c, async payload => { await api(`/companies/${id}`, { method:'PUT', body:JSON.stringify(payload) }); await refreshJobsPage(); });
}
function editJob(id) {
  const j = findById(state.jobs, id);
  openEditModal(`Edit job #${id}`, `<label>Company<select name="company_id">${optionList(state.companies, c => `${c.name} · ${c.country}`, j.company_id)}</select></label><label>Title<input name="title"/></label><label>Location<input name="location"/></label><div class="form-grid"><label>Salary min<input name="salary_min" type="number"/></label><label>Salary max<input name="salary_max" type="number"/></label></div><label>Actor<input name="actor" value="web-ui"/></label>`, j, async payload => { await api(`/jobs/${id}`, { method:'PUT', body:JSON.stringify(payload) }); await refreshJobsPage(); });
}
attachStandardForm('companyForm', '/companies/', refreshJobsPage);
attachStandardForm('jobForm', '/jobs/', refreshJobsPage);
$('#reload').addEventListener('click', refreshJobsPage);
$('#applyJobFilters').addEventListener('click', filterJobs);
refreshJobsPage().catch(error => toast(error, true));
