function renderMetric(label, value, cls = '') {
  return `<div class="metric ${cls}"><span>${label}</span><strong>${value}</strong></div>`;
}

function renderDashboard() {
  const a = state.analytics || {};
  $('#metrics').innerHTML = [
    renderMetric('Applications', a.total_applications ?? state.applications.length),
    renderMetric('Interviews', a.total_interviews ?? state.interviews.length),
    renderMetric('Offer rate', `${a.offer_rate_percent ?? 0}%`, 'success'),
    renderMetric('Rejection rate', `${a.rejection_rate_percent ?? 0}%`, 'danger'),
  ].join('');

  const statusData = a.applications_by_status || {};
  $('#statusRows').innerHTML = Object.keys(statusData).length
    ? Object.entries(statusData).map(([status, total]) => `<tr><td>${statusBadge(status)}</td><td>${total}</td></tr>`).join('')
    : '<tr><td colspan="2" class="empty">No status data yet.</td></tr>';

  const topCompanies = a.top_companies || [];
  $('#companyRows').innerHTML = topCompanies.length
    ? topCompanies.map(row => `<tr><td>${row.company || row.name || safe(row[0])}</td><td>${row.total || row.count || safe(row[1])}</td></tr>`).join('')
    : '<tr><td colspan="2" class="empty">No company data yet.</td></tr>';

  const recent = [...state.applications].sort((x, y) => new Date(y.updated_at || 0) - new Date(x.updated_at || 0)).slice(0, 8);
  $('#recentRows').innerHTML = recent.length ? recent.map(app => `
    <tr><td>#${app.id}</td><td>${userName(app.user_id)}</td><td>${jobTitle(app.job_position_id)}</td><td>${statusBadge(app.status)}</td><td>${safe(app.source)}</td><td>${safe(app.updated_at)}</td></tr>
  `).join('') : '<tr><td colspan="6" class="empty">No applications registered yet.</td></tr>';

  $('#analyticsRaw').textContent = JSON.stringify(a, null, 2);
}

async function initDashboard() {
  try { await loadBaseData(); renderDashboard(); }
  catch (error) { toast(error, true); }
}

$('#refreshDashboard').addEventListener('click', initDashboard);
initDashboard();
