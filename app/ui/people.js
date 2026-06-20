async function refreshPeoplePage() {
  await loadBaseData();
  $('#applicationSelect').innerHTML = optionList(state.applications, a => `#${a.id} · ${userName(a.user_id)} · ${jobTitle(a.job_position_id)}`);
  renderUsers(); renderInterviews();
}
function renderUsers() {
  $('#userRows').innerHTML = state.users.length ? state.users.map(u => `<tr><td>#${u.id}</td><td>${u.name}</td><td>${u.email}</td><td>${statusBadge(u.role)}</td><td><div class="row-actions"><button class="small secondary" data-edit-user="${u.id}">Edit</button><button class="small danger" data-delete-user="${u.id}">Delete</button></div></td></tr>`).join('') : '<tr><td colspan="5" class="empty">No users yet.</td></tr>';
  $all('[data-delete-user]').forEach(b => b.addEventListener('click', () => removeRecord('/users', b.dataset.deleteUser, refreshPeoplePage)));
  $all('[data-edit-user]').forEach(b => b.addEventListener('click', () => editUser(Number(b.dataset.editUser))));
}
function renderInterviews() {
  $('#interviewRows').innerHTML = state.interviews.length ? state.interviews.map(i => `<tr><td>#${i.id}</td><td>${applicationLabel(i.application_id)}</td><td>${safe(i.scheduled_at)}</td><td>${statusBadge(i.interview_type)}</td><td>${safe(i.result)}</td><td><div class="row-actions"><button class="small secondary" data-edit-interview="${i.id}">Edit</button><button class="small danger" data-delete-interview="${i.id}">Delete</button></div></td></tr>`).join('') : '<tr><td colspan="6" class="empty">No interviews yet.</td></tr>';
  $all('[data-delete-interview]').forEach(b => b.addEventListener('click', () => removeRecord('/interviews', b.dataset.deleteInterview, refreshPeoplePage)));
  $all('[data-edit-interview]').forEach(b => b.addEventListener('click', () => editInterview(Number(b.dataset.editInterview))));
}
function editUser(id) {
  const u = findById(state.users, id);
  openEditModal(`Edit user #${id}`, `<label>Name<input name="name"/></label><label>Email<input name="email" type="email"/></label><label>Role<select name="role"><option value="analyst">analyst</option><option value="recruiter">recruiter</option><option value="admin">admin</option></select></label><label>Actor<input name="actor" value="web-ui"/></label>`, u, async payload => { await api(`/users/${id}`, { method:'PUT', body:JSON.stringify(payload) }); await refreshPeoplePage(); });
}
function editInterview(id) {
  const i = findById(state.interviews, id);
  openEditModal(`Edit interview #${id}`, `<label>Application<select name="application_id">${optionList(state.applications, a => `#${a.id} · ${userName(a.user_id)} · ${jobTitle(a.job_position_id)}`, i.application_id)}</select></label><label>Scheduled at<input name="scheduled_at" type="datetime-local"/></label><label>Interview type<select name="interview_type"><option value="screening">screening</option><option value="technical">technical</option><option value="behavioral">behavioral</option><option value="final">final</option></select></label><label>Result<input name="result"/></label><label>Actor<input name="actor" value="web-ui"/></label>`, i, async payload => { await api(`/interviews/${id}`, { method:'PUT', body:JSON.stringify(payload) }); await refreshPeoplePage(); });
}
attachStandardForm('userForm', '/users/', refreshPeoplePage);
attachStandardForm('interviewForm', '/interviews/', refreshPeoplePage);
$('#reload').addEventListener('click', refreshPeoplePage);
refreshPeoplePage().catch(error => toast(error, true));
