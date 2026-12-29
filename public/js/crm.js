/* Web Works India — CRM app */
(async () => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const inr = n => '₹' + Math.round(Number(n) || 0).toLocaleString('en-IN');
  const short = n => { n = Number(n) || 0; return n >= 1e7 ? `₹${(n / 1e7).toFixed(2).replace(/\.?0+$/, '')}Cr` : n >= 1e5 ? `₹${(n / 1e5).toFixed(1).replace(/\.0$/, '')}L` : n >= 1e3 ? `₹${(n / 1e3).toFixed(1).replace(/\.0$/, '')}k` : inr(n); };
  const today = () => { const d = new Date(); d.setMinutes(d.getMinutes() - d.getTimezoneOffset()); return d.toISOString().slice(0, 10); };
  const addDays = n => { const d = new Date(); d.setDate(d.getDate() + n); d.setMinutes(d.getMinutes() - d.getTimezoneOffset()); return d.toISOString().slice(0, 10); };
  const fmtDate = d => d ? new Date(d + (d.length === 10 ? 'T00:00:00' : '')).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: d.slice(0, 4) === String(new Date().getFullYear()) ? undefined : 'numeric' }) : '';
  const ago = d => { const s = (Date.now() - new Date(d)) / 1000; if (s < 60) return 'just now'; if (s < 3600) return Math.floor(s / 60) + ' min ago'; if (s < 86400) return Math.floor(s / 3600) + ' hr ago'; const n = Math.floor(s / 86400); return n === 1 ? 'yesterday' : n < 30 ? n + ' days ago' : fmtDate(new Date(d).toISOString().slice(0, 10)); };
  const dueTag = d => { if (!d) return ''; const t = today(); return d < t ? `<span class="due">Overdue · ${fmtDate(d)}</span>` : d === t ? `<span class="today">Today</span>` : `<span>${fmtDate(d)}</span>`; };
  const wa = (phone, text = '') => `https://wa.me/91${phone}${text ? '?text=' + encodeURIComponent(text) : ''}`;
  const first = n => String(n || '').split(' ')[0];
  // whole rows that open a page, with buttons inside them (a link can't hold another link)
  const goLinks = r => $$('[data-go]', r).forEach(el => { el.onclick = () => location.hash = el.dataset.go; el.onkeydown = e => { if (e.key === 'Enter' && e.target === el) location.hash = el.dataset.go; }; });

  async function api(path, opts = {}) {
    const o = { method: opts.method || (opts.body ? 'POST' : 'GET'), headers: {} };
    if (opts.body) { o.headers['content-type'] = 'application/json'; o.body = JSON.stringify(opts.body); }
    let r; try { r = await fetch('/api' + path, o); } catch { throw new Error('No connection to the server. Check your internet.'); }
    const j = await r.json().catch(() => ({}));
    if (r.status === 401) { location.href = '/crm/' + location.hash; throw new Error('Session ended.'); }
    if (!r.ok) throw new Error(j.error || 'Something went wrong.');
    return j;
  }
  function toast(m, bad) { let b = $('.toasts'); if (!b) { b = document.createElement('div'); b.className = 'toasts'; b.setAttribute('role', 'status'); document.body.append(b); } const t = document.createElement('div'); t.className = 'toast' + (bad ? ' bad' : ''); t.textContent = m; b.append(t); setTimeout(() => t.remove(), 3500); }
  const formData = f => Object.fromEntries(new FormData(f));
  function formErr(f, m) { f.querySelector('.err')?.remove(); if (!m) return; const p = document.createElement('p'); p.className = 'err'; p.setAttribute('role', 'alert'); p.textContent = m; f.prepend(p); p.scrollIntoView({ block: 'nearest' }); }
  async function submit(f, fn) { const b = f.querySelector('button[type=submit]'); b && (b.disabled = true); try { formErr(f); await fn(); } catch (e) { formErr(f, e.message); } finally { b && (b.disabled = false); } }

  /* ---------- boot ---------- */
  let META;
  try { META = await api('/crm/meta'); } catch { return; }
  const ME = META.me, ADMIN = ME.role === 'admin';
  const STAGE_LABEL = { new: 'New', contacted: 'Contacted', proposal: 'Proposal sent', negotiation: 'Negotiation', won: 'Won', lost: 'Lost' };
  const SRC_LABEL = { website: 'Website', audit: 'Audit request', manual: 'Added manually', referral: 'Referral', justdial: 'Justdial', instagram: 'Instagram', google: 'Google', whatsapp: 'WhatsApp', other: 'Other' };
  const PST_LABEL = { planning: 'Planning', in_progress: 'In progress', review: 'Client review', live: 'Live', on_hold: 'On hold', cancelled: 'Cancelled' };
  const SERVICES = ['Business websites', 'E-commerce stores', 'Custom web apps and SaaS', 'ERP and CRM software', 'SEO and local search', 'WhatsApp and business automation', 'UI/UX design', 'Hosting, maintenance and security'];
  const badge = (k, map) => `<span class="badge b-${k}">${esc(map[k] || k)}</span>`;
  const userOpts = (sel, none = 'Unassigned') => `<option value="">${none}</option>` + META.users.map(u => `<option value="${u.id}"${String(u.id) === String(sel) ? ' selected' : ''}>${esc(u.name)}</option>`).join('');
  const opts = (map, sel) => Object.entries(map).map(([k, v]) => `<option value="${k}"${k === sel ? ' selected' : ''}>${esc(v)}</option>`).join('');

  const IC = {
    dash: '<path d="M3 13h8V3H3zM13 21h8V11h-8zM13 3v6h8V3zM3 21h8v-6H3z"/>', leads: '<path d="M4 4h4v16H4zM10 4h4v11h-4zM16 4h4v7h-4z"/>', bell: '<path d="M6 16V11a6 6 0 0 1 12 0v5l2 2H4z"/><path d="M10 21h4"/>',
    clients: '<circle cx="9" cy="8" r="3.5"/><path d="M2 20a7 7 0 0 1 14 0M17 11a3 3 0 1 0 0-6M22 20a6 6 0 0 0-5-6"/>', proj: '<path d="M3 7h18v13H3zM8 7V4h8v3"/>', pay: '<path d="M3 6h18v12H3zM3 10h18M7 15h3"/>',
    team: '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>', set: '<circle cx="12" cy="12" r="3"/><path d="M19 12a7 7 0 0 0-.1-1.2l2-1.6-2-3.4-2.4 1a7 7 0 0 0-2-1.2L14 3h-4l-.5 2.6a7 7 0 0 0-2 1.2l-2.4-1-2 3.4 2 1.6a7 7 0 0 0 0 2.4l-2 1.6 2 3.4 2.4-1a7 7 0 0 0 2 1.2L10 21h4l.5-2.6a7 7 0 0 0 2-1.2l2.4 1 2-3.4-2-1.6c.1-.4.1-.8.1-1.2z"/>',
    phone: '<path d="M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2z"/>', plus: '<path d="M12 5v14M5 12h14"/>',
  };
  const svg = k => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${IC[k]}</svg>`;
  const NAV = [['dashboard', 'Overview', 'dash'], ['projects', 'Projects', 'proj'], ['clients', 'Clients', 'clients'], ['payments', 'Payments', 'pay'], ['leads', 'Leads', 'leads'], ['followups', 'Follow-ups', 'bell']]
    .concat(ADMIN ? [['team', 'Team', 'team']] : []).concat([['settings', 'Settings', 'set']]);
  $('#nav').innerHTML = NAV.map(([k, t, i]) => `<a href="#/${k}" data-k="${k}">${svg(i)}${t}${k === 'followups' ? '<span class="count" id="dueCount" hidden></span>' : ''}</a>`).join('');
  $('#me').innerHTML = `<b>${esc(ME.name)}</b>${ADMIN ? 'Admin' : 'Team member'} · <a href="#" id="logout">Log out</a>`;
  $('#logout').onclick = async e => { e.preventDefault(); await fetch('/api/auth/logout', { method: 'POST' }); location.href = '/crm/'; };
  $('#menuBtn').onclick = () => document.body.classList.toggle('nav-open');
  async function refreshDue() { try { const s = await api('/crm/stats'); const c = $('#dueCount'); c.hidden = !s.due_followups; c.textContent = s.due_followups; return s; } catch { } }

  /* ---------- drawer ---------- */
  const drawer = $('#drawer');
  function openDrawer(title, sub, html) { $('#dTitle').textContent = title; $('#dSub').innerHTML = sub || ''; $('#dBody').innerHTML = html; drawer.classList.add('open'); drawer.setAttribute('aria-hidden', 'false'); document.body.style.overflow = 'hidden'; $('#dBody').scrollTop = 0; return $('#dBody'); }
  function closeDrawer() { drawer.classList.remove('open'); drawer.setAttribute('aria-hidden', 'true'); document.body.style.overflow = ''; }
  $('.close', drawer).onclick = closeDrawer;
  drawer.addEventListener('click', e => { if (e.target === drawer) closeDrawer(); });
  addEventListener('keydown', e => { if (e.key === 'Escape' && drawer.classList.contains('open')) closeDrawer(); });

  /* ---------- router ---------- */
  const view = $('#view');
  const routes = { dashboard, leads, followups, clients, projects, payments, team, settings };
  async function route() {
    const [, name = 'dashboard', arg] = location.hash.split('/');
    const fn = routes[name] && (name !== 'team' || ADMIN) ? routes[name] : dashboard;
    $$('#nav a').forEach(a => a.classList.toggle('on', a.dataset.k === name));
    document.body.classList.remove('nav-open');
    view.innerHTML = '<p class="note">Loading…</p>';
    try { await fn(arg); } catch (e) { view.innerHTML = `<div class="card empty"><b>Couldn't load this page.</b>${esc(e.message)}</div>`; }
    refreshDue();
  }
  addEventListener('hashchange', route);
  const reload = () => route();

  /* ---------- tooltip for charts ---------- */
  const tip = document.createElement('div'); tip.className = 'tip'; tip.hidden = true; document.body.append(tip);
  document.addEventListener('pointerover', e => { const t = e.target.closest('[data-tip]'); if (!t) return; tip.textContent = t.dataset.tip; tip.hidden = false; const r = t.getBoundingClientRect(); tip.style.left = r.left + r.width / 2 + 'px'; tip.style.top = r.top + 'px'; });
  document.addEventListener('pointerout', e => { if (e.target.closest('[data-tip]')) tip.hidden = true; });
  ['pointerdown', 'scroll', 'hashchange'].forEach(ev => addEventListener(ev, () => tip.hidden = true, { passive: true, capture: true }));

  /* ================= DASHBOARD ================= */
  const pct = (a, b) => b ? Math.min(100, Math.round(a / b * 100)) : 0;
  const ATT = { money: 'Payment due', late: 'Past deadline', deadline: 'Deadline soon', renewal: 'Renewal', done: 'All work done', task: 'Work due' };
  const remindText = (name, title, amount, label, due) => `Hello ${first(name)}, a gentle reminder from Web Works India: ${inr(amount)} is due for "${title}"${label ? ` (${label}${due ? `, due ${fmtDate(due)}` : ''})` : ''}. Please let us know once it is done. Thank you!`;
  const workBar = p => p.progress === null || p.progress === undefined ? '<span class="note">No work list</span>' : `<div class="pbar" data-tip="${p.tasks_done} of ${p.tasks_total} done"><i style="width:${p.progress}%"></i></div><small>${p.progress}% work done</small>`;
  async function dashboard() {
    const d = await api('/crm/work/overview'), m = d.money, hour = new Date().getHours();
    const maxM = Math.max(1, ...d.months.map(x => Math.max(x.received, x.spent)));
    const delta = m.last_month ? Math.round((m.month - m.last_month) / m.last_month * 100) : null;
    const attItem = a => {
      const when = a.date ? dueTag(a.date) : '';
      const sub = { money: `${esc(a.client)} · ${esc(a.label)}`, late: `${esc(a.client)} · ${a.progress ?? '—'}% done`, deadline: `${esc(a.client)} · ${a.progress ?? '—'}% done`, renewal: `${esc(a.domain || a.project)} · ${esc(a.client)}`, done: `${esc(a.client)} · mark it live?`, task: `${esc(a.project)} · ${esc(a.client)}` }[a.kind];
      const head = a.kind === 'money' ? `<b>${inr(a.amount)} · ${esc(a.project)}</b>` : a.kind === 'task' ? `<b>${esc(a.label)}</b>` : `<b>${esc(a.project)}</b>`;
      const btn = a.kind === 'money' && a.phone ? `<a class="btn btn--wa btn--sm" target="_blank" rel="noopener" href="${wa(a.phone, remindText(a.client, a.project, a.amount, a.label, a.date))}" onclick="event.stopPropagation()">Remind</a>`
        : a.kind === 'done' ? `<button class="btn btn--sm" data-live="${a.project_id}">Mark live</button>` : a.kind === 'task' ? `<button class="btn btn--ghost btn--sm" data-tick="${a.task_id}">Done</button>` : '';
      return `<div class="item att att--${a.kind}" data-go="#/projects/${a.project_id}" tabindex="0"><span class="att-k">${ATT[a.kind]}</span><div class="grow">${head}<small>${sub}</small></div><small>${when}</small>${btn}</div>`;
    };
    view.innerHTML = `
      <div class="top"><div><h1>Good ${hour < 12 ? 'morning' : hour < 17 ? 'afternoon' : 'evening'}, ${esc(first(ME.name))}</h1><div class="sub">${new Date().toLocaleDateString('en-IN', { weekday: 'long', day: 'numeric', month: 'long' })}</div></div>
        <div class="tools"><button class="btn btn--ghost" id="addLead">${svg('plus')}Add lead</button><button class="btn" id="newP">${svg('plus')}New project</button></div></div>
      <div class="stats">
        <a class="stat" href="#/projects"><span>Total business</span><b>${short(m.business)}</b><small>${d.active.length} active project${d.active.length === 1 ? '' : 's'}</small></a>
        <a class="stat" href="#/payments"><span>Received</span><b>${short(m.received)}</b><small>${pct(m.received, m.business)}% of all work</small></a>
        <a class="stat${m.overdue ? ' stat--bad' : m.balance ? ' stat--hot' : ''}" href="#/projects/due"><span>Still to collect</span><b>${short(m.balance)}</b><small>${m.overdue ? `${short(m.overdue)} overdue` : 'nothing overdue'}</small></a>
        <div class="stat"><span>This month</span><b>${short(m.month)}</b><small>${delta === null ? `last month ${short(m.last_month)}` : `${delta >= 0 ? '▲' : '▼'} ${Math.abs(delta)}% vs last month`}</small></div>
        <div class="stat"><span>Profit</span><b>${short(m.profit)}</b><small>${short(m.spent)} spent on jobs</small></div>
        <a class="stat${d.follow ? ' stat--hot' : ''}" href="#/followups"><span>Follow-ups due</span><b>${d.follow}</b><small>leads to call</small></a>
      </div>
      <div class="dash">
        <div class="stack">
          <div class="card"><div class="card-h"><h3>Needs attention</h3><span class="note">${d.attention.length || ''}</span></div>${d.attention.length ? `<div class="list">${d.attention.map(attItem).join('')}</div>` : '<div class="empty"><b>All clear.</b>No dues, deadlines or renewals need you today.</div>'}</div>
          <div class="card"><div class="card-h"><h3>Active projects</h3><a class="note" href="#/projects">All projects →</a></div>${d.active.length ? `<div class="list">${d.active.map(p => `<a class="item pj" href="#/projects/${p.id}"><div class="grow"><b>${esc(p.title)}</b><small>${esc(p.client)}${p.due_date ? ' · ' : ''}${p.due_date ? dueTag(p.due_date) : ''}</small></div>
              <div class="pj-w">${workBar(p)}</div><div class="pj-m"><b>${p.balance ? inr(p.balance) : '<span class="badge b-won">Paid</span>'}</b><small>${p.balance ? `due of ${short(p.value)}` : short(p.value)}</small></div></a>`).join('')}</div>` : '<div class="empty"><b>No active projects.</b>Start one with New project.</div>'}</div>
        </div>
        <div class="stack">
          <div class="card"><div class="card-h"><h3>Money per month</h3><span class="legend"><i class="lg-in"></i>Received <i class="lg-out"></i>Spent</span></div>
            <div class="bars bars--2">${d.months.map(x => `<div class="bar" data-tip="${x.label}: received ${inr(x.received)}, spent ${inr(x.spent)}"><span class="bb">${x.received ? `<em style="bottom:calc(${x.received / maxM * 100}% + 4px)">${short(x.received)}</em>` : ''}<i style="height:${x.received / maxM * 100}%"></i><i class="out" style="height:${x.spent / maxM * 100}%"></i></span></div>`).join('')}</div>
            <div class="bar-labels">${d.months.map(x => `<span>${x.label}</span>`).join('')}</div></div>
          <div class="card"><div class="card-h"><h3>Who owes money</h3><a class="note" href="#/projects/due">See all →</a></div>${d.dues.length ? `<div class="list">${d.dues.map(p => `<a class="item" href="#/projects/${p.id}"><div class="grow"><b>${esc(p.client)}</b><small>${esc(p.title)}</small></div><div style="text-align:right"><b${p.overdue ? ' class="due"' : ''}>${inr(p.balance)}</b><small style="display:block">${p.overdue ? `${inr(p.overdue)} overdue` : p.next?.due_date ? 'next ' + fmtDate(p.next.due_date) : 'no date set'}</small></div></a>`).join('')}</div>` : '<p class="note">Nobody owes you anything right now.</p>'}</div>
          <div class="card"><div class="card-h"><h3>Latest payments</h3><a class="note" href="#/payments">All →</a></div>${d.recent.length ? `<div class="list">${d.recent.map(x => `<a class="item" href="#/projects/${x.project_id}"><div class="grow"><b>${esc(x.client)}</b><small>${esc(x.project)} · ${esc(x.method || '')}</small></div><div style="text-align:right"><b class="ok">+${inr(x.amount)}</b><small style="display:block">${fmtDate(x.paid_on)}</small></div></a>`).join('')}</div>` : '<p class="note">No payments recorded yet.</p>'}</div>
        </div>
      </div>`;
    $('#addLead').onclick = () => leadForm();
    $('#newP').onclick = () => newProject();
    goLinks(view);
    $$('[data-live]', view).forEach(b => b.onclick = async e => { e.preventDefault(); e.stopPropagation(); try { await api(`/crm/projects/${b.dataset.live}/status`, { method: 'PATCH', body: { status: 'live' } }); toast('Marked live.'); reload(); } catch (x) { toast(x.message, 1); } });
    $$('[data-tick]', view).forEach(b => b.onclick = async e => { e.preventDefault(); e.stopPropagation(); try { await api(`/crm/tasks/${b.dataset.tick}`, { method: 'PATCH', body: { done: true } }); toast('Done.'); reload(); } catch (x) { toast(x.message, 1); } });
  }

  /* ================= LEADS ================= */
  let leadMode = localStorage.getItem('wwi-lead-mode') || 'board';
  async function leads() {
    const f = JSON.parse(sessionStorage.getItem('wwi-lf') || '{}');
    view.innerHTML = `
      <div class="top"><div><h1>Leads</h1><div class="sub">Drag a card to change its stage. Click to open it.</div></div>
        <div class="tools">
          <input class="input" id="lq" type="search" placeholder="Search name, phone, service" value="${esc(f.q || '')}">
          <select class="input" id="lo"><option value="">Everyone</option><option value="me"${f.owner === 'me' ? ' selected' : ''}>My leads</option>${META.users.map(u => `<option value="${u.id}"${String(u.id) === f.owner ? ' selected' : ''}>${esc(u.name)}</option>`).join('')}</select>
          <select class="input" id="ls"><option value="">All sources</option>${opts(SRC_LABEL, f.source)}</select>
          <span class="seg"><button type="button" data-m="board" aria-pressed="${leadMode === 'board'}">Board</button><button type="button" data-m="list" aria-pressed="${leadMode === 'list'}">List</button></span>
          <button class="btn" id="addLead">${svg('plus')}Add lead</button>
        </div></div>
      <div id="lv"></div>`;
    const load = async () => {
      const q = { q: $('#lq').value.trim(), owner: $('#lo').value, source: $('#ls').value };
      sessionStorage.setItem('wwi-lf', JSON.stringify(q));
      const p = new URLSearchParams(Object.entries(q).filter(([, v]) => v));
      const list = await api('/crm/leads?' + p);
      leadMode === 'board' ? board(list) : leadTable(list);
    };
    let t; $('#lq').oninput = () => { clearTimeout(t); t = setTimeout(load, 250); };
    $('#lo').onchange = load; $('#ls').onchange = load;
    $$('.seg button', view).forEach(b => b.onclick = () => { leadMode = b.dataset.m; localStorage.setItem('wwi-lead-mode', leadMode); $$('.seg button', view).forEach(x => x.setAttribute('aria-pressed', x === b)); load(); });
    $('#addLead').onclick = () => leadForm();
    await load();
  }
  function board(list) {
    const lv = $('#lv');
    lv.innerHTML = `<div class="board">${META.stages.map(st => { const items = list.filter(l => l.stage === st); const v = items.reduce((a, l) => a + (l.value || 0), 0);
      return `<div class="col" data-stage="${st}"><div class="col-head"><b>${STAGE_LABEL[st]} · ${items.length}</b><span>${v ? short(v) : ''}</span></div>
        ${items.map(l => `<div class="lead" draggable="true" data-id="${l.id}" tabindex="0"><b>${esc(l.name)}</b><small>${esc(l.service || l.company || SRC_LABEL[l.source])}</small>
          <div class="row"><span>${l.value ? short(l.value) : ''}</span><span>${l.stage === 'won' || l.stage === 'lost' ? esc(first(l.owner)) : dueTag(l.next_followup) || esc(first(l.owner))}</span></div></div>`).join('')}</div>`; }).join('')}</div>`;
    let dragId = null;
    $$('.lead', lv).forEach(c => {
      c.onclick = () => openLead(c.dataset.id);
      c.onkeydown = e => { if (e.key === 'Enter') openLead(c.dataset.id); };
      c.ondragstart = e => { dragId = c.dataset.id; c.classList.add('dragging'); e.dataTransfer.effectAllowed = 'move'; };
      c.ondragend = () => c.classList.remove('dragging');
    });
    $$('.col', lv).forEach(col => {
      col.ondragover = e => { e.preventDefault(); col.classList.add('over'); };
      col.ondragleave = () => col.classList.remove('over');
      col.ondrop = async e => {
        e.preventDefault(); col.classList.remove('over'); if (!dragId) return;
        const st = col.dataset.stage, l = list.find(x => String(x.id) === dragId); if (!l || l.stage === st) return;
        if (st === 'won' && !l.client_id) { openLead(dragId, true); return; }
        const body = { stage: st };
        if (st === 'lost') { const r = prompt(`Why was "${l.name}" lost? (optional)`, ''); if (r === null) return; body.lost_reason = r; }
        try { await api(`/crm/leads/${dragId}`, { method: 'PATCH', body }); toast(`Moved to ${STAGE_LABEL[st]}.`); reload(); } catch (x) { toast(x.message, 1); }
      };
    });
  }
  function leadTable(list) {
    $('#lv').innerHTML = list.length ? `<div class="table-wrap"><table><thead><tr><th>Lead</th><th>Service</th><th>Stage</th><th>Follow-up</th><th>Owner</th><th class="num">Value</th><th>Added</th></tr></thead><tbody>
      ${list.map(l => `<tr class="click" data-id="${l.id}"><td><b>${esc(l.name)}</b><small>${esc(l.phone || '')}${l.company ? ' · ' + esc(l.company) : ''}</small></td><td>${esc(l.service || '—')}<small>${SRC_LABEL[l.source]}</small></td><td>${badge(l.stage, STAGE_LABEL)}</td><td>${l.stage === 'won' || l.stage === 'lost' ? '' : dueTag(l.next_followup) || '<span class="note">Not set</span>'}</td><td>${esc(l.owner || '—')}</td><td class="num">${l.value ? inr(l.value) : ''}</td><td>${ago(l.created_at)}</td></tr>`).join('')}</tbody></table></div>`
      : '<div class="card empty"><b>No leads match.</b>Website enquiries appear here automatically, or add one yourself.</div>';
    $$('tr.click').forEach(r => r.onclick = () => openLead(r.dataset.id));
  }

  function leadForm(l = {}) {
    const edit = !!l.id;
    const b = openDrawer(edit ? `Edit ${l.name}` : 'Add a lead', edit ? '' : 'For enquiries from calls, Justdial, referrals or walk-ins.', `
      <form class="sect" id="lfm" novalidate>
        <div class="grid2"><div class="field"><label>Name</label><input name="name" required value="${esc(l.name || '')}"></div><div class="field"><label>Mobile</label><input name="phone" type="tel" inputmode="tel" value="${esc(l.phone || '')}"></div></div>
        <div class="grid2"><div class="field"><label>Business name</label><input name="company" value="${esc(l.company || '')}"></div><div class="field"><label>Email</label><input name="email" type="email" value="${esc(l.email || '')}"></div></div>
        <div class="grid2"><div class="field"><label>Service</label><input name="service" list="svcList" value="${esc(l.service || '')}"><datalist id="svcList">${SERVICES.map(s => `<option value="${s}">`).join('')}</datalist></div><div class="field"><label>Source</label><select name="source">${opts(SRC_LABEL, l.source || 'manual')}</select></div></div>
        <div class="grid3"><div class="field"><label>Deal value (₹)</label><input name="value" inputmode="numeric" value="${l.value ?? ''}"></div><div class="field"><label>Owner</label><select name="owner_id">${userOpts(edit ? l.owner_id : ME.id)}</select></div><div class="field"><label>Follow up on</label><input name="next_followup" type="date" value="${l.next_followup || (edit ? '' : addDays(1))}"></div></div>
        <div class="grid2"><div class="field"><label>Website</label><input name="website" value="${esc(l.website || '')}"></div><div class="field"><label>Budget</label><input name="budget" value="${esc(l.budget || '')}"></div></div>
        <div class="field"><label>Requirement</label><textarea name="message">${esc(l.message || '')}</textarea></div>
        <div class="actions"><button class="btn" type="submit">${edit ? 'Save changes' : 'Add lead'}</button>${edit ? `<button class="btn btn--ghost" type="button" id="back">Cancel</button>` : ''}</div>
      </form>`);
    const f = $('#lfm', b);
    edit && ($('#back', b).onclick = () => openLead(l.id));
    f.onsubmit = e => { e.preventDefault(); submit(f, async () => {
      if (edit) { await api(`/crm/leads/${l.id}`, { method: 'PUT', body: formData(f) }); toast('Lead saved.'); openLead(l.id); }
      else { const r = await api('/crm/leads', { body: formData(f) }); toast('Lead added.'); openLead(r.id); }
      if (location.hash.startsWith('#/leads') || location.hash.startsWith('#/dashboard') || !location.hash) reload();
    }); };
  }

  async function openLead(id, convert = false) {
    const l = await api(`/crm/leads/${id}`);
    const closed = l.stage === 'won' || l.stage === 'lost';
    const b = openDrawer(l.name, `${badge(l.stage, STAGE_LABEL)} &nbsp;${SRC_LABEL[l.source]} · added ${ago(l.created_at)}`, `
      <div class="sect"><div class="actions">
        ${l.phone ? `<a class="btn btn--dark" href="tel:+91${l.phone}">${svg('phone')}Call ${esc(l.phone)}</a><a class="btn btn--wa" target="_blank" rel="noopener" href="${wa(l.phone, `Hello ${first(l.name)}, this is ${first(ME.name)} from Web Works India.`)}">WhatsApp</a>` : ''}
        ${l.email ? `<a class="btn btn--ghost" href="mailto:${esc(l.email)}">Email</a>` : ''}
        <button class="btn btn--ghost" id="edit">Edit details</button>
        ${l.client_id ? `<a class="btn btn--ghost" href="#/clients/${l.client_id}">Open client</a>` : ''}
      </div></div>
      <div class="sect"><h3>Stage</h3><div class="stages">${META.stages.map(s => `<button type="button" data-st="${s}" class="${s === l.stage ? 'on' : ''}">${STAGE_LABEL[s]}</button>`).join('')}</div>
        ${l.stage === 'lost' && l.lost_reason ? `<p class="note" style="margin:10px 0 0">Reason: ${esc(l.lost_reason)}</p>` : ''}
        <div class="grid3" style="margin-top:14px">
          <div class="field"><label>Follow up on</label><input type="date" id="nf" value="${l.next_followup || ''}"${closed ? ' disabled' : ''}></div>
          <div class="field"><label>Owner</label><select id="ow">${userOpts(l.owner_id)}</select></div>
          <div class="field"><label>Deal value (₹)</label><input id="val" inputmode="numeric" value="${l.value ?? ''}"></div></div>
        ${closed ? '' : `<div class="actions"><button class="btn btn--ghost btn--sm" data-q="1">Tomorrow</button><button class="btn btn--ghost btn--sm" data-q="3">In 3 days</button><button class="btn btn--ghost btn--sm" data-q="7">Next week</button></div>`}
      </div>
      <div class="sect" id="convBox" ${l.client_id ? 'hidden' : ''}><h3>Won the deal?</h3>
        <form id="conv" ${convert ? '' : 'hidden'} novalidate>
          <div class="grid2"><div class="field"><label>Project title</label><input name="title" value="${esc(l.service || '')}" placeholder="e.g. Clinic website"></div><div class="field"><label>Project value (₹)</label><input name="value" inputmode="numeric" value="${l.value ?? ''}"></div></div>
          <div class="grid3"><div class="field"><label>Advance received (₹)</label><input name="advance" inputmode="numeric"></div><div class="field"><label>Paid by</label><select name="method"><option>UPI</option><option>Bank transfer</option><option>Cash</option><option>Cheque</option><option>Card</option></select></div><div class="field"><label>Due date</label><input name="due_date" type="date"></div></div>
          <button class="btn" type="submit">Mark won and create client</button>
        </form>
        <button class="btn" id="showConv" ${convert ? 'hidden' : ''}>Convert to client</button>
      </div>
      <div class="sect"><h3>Log an update</h3>
        <form id="act" novalidate>
          <div class="stages" style="margin-bottom:10px">${[['call', 'Call'], ['whatsapp', 'WhatsApp'], ['meeting', 'Meeting'], ['email', 'Email'], ['note', 'Note']].map(([k, t], i) => `<button type="button" data-k="${k}" class="${i === 0 ? 'on' : ''}">${t}</button>`).join('')}</div>
          <div class="field"><textarea name="body" placeholder="What happened? e.g. Spoke to him, wants a quote for 8 pages by Friday."></textarea></div>
          <div class="grid2"><div class="field"><label>Next follow-up <span class="note">(optional)</span></label><input name="next_followup" type="date"></div><div class="field" style="display:flex;align-items:flex-end"><button class="btn btn--block" type="submit">Save update</button></div></div>
        </form>
      </div>
      <div class="sect"><h3>Details</h3><div class="kv">
        ${[['Phone', l.phone], ['Email', l.email], ['Business', l.company], ['Website', l.website], ['Service', l.service], ['Budget', l.budget], ['Requirement', l.message]].filter(r => r[1]).map(([k, v]) => `<span>${k}</span><div style="white-space:pre-wrap">${esc(v)}</div>`).join('') || '<span>No details</span><div></div>'}
      </div></div>
      <div class="sect"><h3>History</h3><ul class="timeline">${l.activities.map(a => `<li class="k-${a.kind}"><p>${esc(a.body)}</p><small>${a.kind !== 'system' ? a.kind[0].toUpperCase() + a.kind.slice(1) + ' · ' : ''}${esc(a.user_name || 'System')} · ${ago(a.created_at)}</small></li>`).join('')}</ul></div>
      ${ADMIN ? `<button class="btn btn--danger" id="del">Delete lead</button>` : ''}`);
    const patch = async (body, msg) => { try { await api(`/crm/leads/${id}`, { method: 'PATCH', body }); msg && toast(msg); openLead(id); if (location.hash.match(/leads|followups|dashboard/) || !location.hash) reload(); } catch (x) { toast(x.message, 1); } };
    $$('[data-st]', b).forEach(btn => btn.onclick = () => {
      const st = btn.dataset.st; if (st === l.stage) return;
      if (st === 'won' && !l.client_id) { $('#conv', b).hidden = false; $('#showConv', b).hidden = true; $('#conv', b).scrollIntoView({ behavior: 'smooth', block: 'center' }); return; }
      const body = { stage: st }; if (st === 'lost') { const r = prompt('Why was this lead lost? (optional)', ''); if (r === null) return; body.lost_reason = r; }
      patch(body, `Moved to ${STAGE_LABEL[st]}.`);
    });
    $('#nf', b).onchange = e => patch({ next_followup: e.target.value }, 'Follow-up date saved.');
    $$('[data-q]', b).forEach(x => x.onclick = () => patch({ next_followup: addDays(+x.dataset.q) }, 'Follow-up date saved.'));
    $('#ow', b).onchange = e => patch({ owner_id: e.target.value }, 'Owner changed.');
    $('#val', b).onchange = e => patch({ value: e.target.value }, 'Value saved.');
    $('#edit', b).onclick = () => leadForm(l);
    const sc = $('#showConv', b); sc && (sc.onclick = () => { $('#conv', b).hidden = false; sc.hidden = true; });
    const conv = $('#conv', b);
    conv && (conv.onsubmit = e => { e.preventDefault(); submit(conv, async () => { const r = await api(`/crm/leads/${id}/convert`, { body: formData(conv) }); toast('Deal won. Client and project created.'); closeDrawer(); location.hash = `#/projects/${r.project_id}`; }); });
    let kind = 'call';
    $$('#act [data-k]', b).forEach(x => x.onclick = () => { kind = x.dataset.k; $$('#act [data-k]', b).forEach(y => y.classList.toggle('on', y === x)); });
    const act = $('#act', b);
    act.onsubmit = e => { e.preventDefault(); submit(act, async () => { const d = formData(act); await api(`/crm/leads/${id}/activities`, { body: { ...d, kind, mark_contacted: kind !== 'note' } }); toast('Update saved.'); openLead(id); if (location.hash.match(/leads|followups|dashboard/) || !location.hash) reload(); }); };
    const del = $('#del', b); del && (del.onclick = async () => { if (!confirm(`Delete ${l.name} and its history? This can't be undone.`)) return; await api(`/crm/leads/${id}`, { method: 'DELETE' }); toast('Lead deleted.'); closeDrawer(); reload(); });
  }

  /* ================= FOLLOW-UPS ================= */
  async function followups() {
    const [due, open] = await Promise.all([api('/crm/leads?due=1'), api('/crm/leads?open=1')]);
    const upcoming = open.filter(l => l.next_followup && l.next_followup > today()).sort((a, b) => a.next_followup.localeCompare(b.next_followup));
    const none = open.filter(l => !l.next_followup);
    const sect = (title, list, empty) => `<div class="card" style="margin-bottom:16px"><h3>${title} · ${list.length}</h3>${list.length ? `<div class="list">${list.map(l => `<div class="item" data-lead="${l.id}"><div class="grow"><b>${esc(l.name)}</b><small>${esc(l.service || SRC_LABEL[l.source])} · ${STAGE_LABEL[l.stage]}${l.owner ? ' · ' + esc(l.owner) : ''}</small></div><small>${dueTag(l.next_followup)}</small>${l.phone ? `<a class="btn btn--ghost btn--sm" href="tel:+91${l.phone}" onclick="event.stopPropagation()">Call</a><a class="btn btn--wa btn--sm" target="_blank" rel="noopener" href="${wa(l.phone)}" onclick="event.stopPropagation()">WhatsApp</a>` : ''}</div>`).join('')}</div>` : `<p class="note">${empty}</p>`}</div>`;
    view.innerHTML = `<div class="top"><div><h1>Follow-ups</h1><div class="sub">Call these people today. Log the call and set the next date.</div></div></div>
      ${sect('Due today and overdue', due, 'Nothing due. Good work.')}${sect('Coming up', upcoming.slice(0, 40), 'No upcoming follow-ups.')}${sect('Open leads with no follow-up date', none, 'Every open lead has a follow-up date.')}`;
    $$('[data-lead]', view).forEach(el => el.onclick = () => openLead(el.dataset.lead));
  }

  /* ================= CLIENTS ================= */
  async function clients(id) {
    if (id) return clientPage(id);
    view.innerHTML = `<div class="top"><div><h1>Clients</h1><div class="sub">Everyone you work for, with what they owe.</div></div>
      <div class="tools"><input class="input" id="cq" type="search" placeholder="Search clients"><button class="btn" id="addC">${svg('plus')}Add client</button></div></div><div id="cv"></div>`;
    const load = async () => {
      const list = await api('/crm/clients?q=' + encodeURIComponent($('#cq').value.trim()));
      $('#cv').innerHTML = list.length ? `<div class="table-wrap"><table><thead><tr><th>Client</th><th>Contact</th><th class="num">Projects</th><th class="num">Billed</th><th class="num">Received</th><th class="num">Due</th></tr></thead><tbody>
        ${list.map(c => `<tr class="click" data-id="${c.id}"><td><b>${esc(c.name)}</b><small>${esc(c.company || '')}</small></td><td>${esc(c.phone || '')}<small>${esc(c.email || '')}</small></td><td class="num">${c.projects}</td><td class="num">${inr(c.billed)}</td><td class="num">${inr(c.paid)}</td><td class="num">${c.billed - c.paid > 0 ? `<b style="color:var(--warn)">${inr(c.billed - c.paid)}</b>` : '<span class="badge b-won">Paid</span>'}</td></tr>`).join('')}</tbody></table></div>`
        : '<div class="card empty"><b>No clients yet.</b>Convert a won lead, or add a client directly.</div>';
      $$('tr.click', view).forEach(r => r.onclick = () => location.hash = `#/clients/${r.dataset.id}`);
    };
    let t; $('#cq').oninput = () => { clearTimeout(t); t = setTimeout(load, 250); };
    $('#addC').onclick = () => clientForm();
    await load();
  }
  function clientForm(c = {}) {
    const edit = !!c.id;
    const b = openDrawer(edit ? `Edit ${c.name}` : 'Add a client', '', `<form class="sect" id="cf" novalidate>
      <div class="grid2"><div class="field"><label>Name</label><input name="name" required value="${esc(c.name || '')}"></div><div class="field"><label>Business name</label><input name="company" value="${esc(c.company || '')}"></div></div>
      <div class="grid2"><div class="field"><label>Mobile</label><input name="phone" type="tel" value="${esc(c.phone || '')}"></div><div class="field"><label>Email</label><input name="email" type="email" value="${esc(c.email || '')}"></div></div>
      <div class="grid2"><div class="field"><label>GSTIN</label><input name="gstin" value="${esc(c.gstin || '')}"></div><div class="field"><label>Address</label><input name="address" value="${esc(c.address || '')}"></div></div>
      <div class="field"><label>Notes</label><textarea name="notes">${esc(c.notes || '')}</textarea></div>
      <button class="btn" type="submit">${edit ? 'Save changes' : 'Add client'}</button></form>`);
    const f = $('#cf', b);
    f.onsubmit = e => { e.preventDefault(); submit(f, async () => {
      if (edit) { await api(`/crm/clients/${c.id}`, { method: 'PUT', body: formData(f) }); toast('Client saved.'); closeDrawer(); reload(); }
      else { const r = await api('/crm/clients', { body: formData(f) }); toast('Client added.'); closeDrawer(); location.hash = `#/clients/${r.id}`; }
    }); };
  }
  async function clientPage(id) {
    const c = await api(`/crm/clients/${id}`);
    const billed = c.projects.filter(p => p.status !== 'cancelled').reduce((a, p) => a + p.value, 0), paid = c.payments.reduce((a, p) => a + p.amount, 0);
    view.innerHTML = `
      <div class="top"><div><div class="sub"><a href="#/clients">Clients</a> /</div><h1>${esc(c.name)}</h1><div class="sub">${esc([c.company, c.phone, c.email].filter(Boolean).join(' · '))}</div></div>
        <div class="tools">${c.phone ? `<a class="btn btn--dark" href="tel:+91${c.phone}">${svg('phone')}Call</a><a class="btn btn--wa" target="_blank" rel="noopener" href="${wa(c.phone, `Hello ${first(c.name)}, this is ${first(ME.name)} from Web Works India.`)}">WhatsApp</a>` : ''}<button class="btn btn--ghost" id="editC">Edit</button><button class="btn" id="addP">${svg('plus')}Add project</button></div></div>
      <div class="stats"><div class="stat"><span>Total billed</span><b>${inr(billed)}</b></div><div class="stat"><span>Received</span><b>${inr(paid)}</b></div><div class="stat${billed - paid > 0 ? ' stat--hot' : ''}"><span>Still due</span><b>${inr(Math.max(0, billed - paid))}</b></div><div class="stat"><span>Projects</span><b>${c.projects.length}</b></div></div>
      <div class="dash">
        <div class="stack">
          <div class="card"><h3>Projects</h3>${c.projects.length ? `<div class="list">${c.projects.map(p => `<div class="item" data-p="${p.id}"><div class="grow"><b>${esc(p.title)}</b><small>${esc(p.service || '')}${p.due_date ? ' · due ' + fmtDate(p.due_date) : ''}${p.domain ? ' · ' + esc(p.domain) : ''}</small><div class="progress" data-tip="${inr(p.paid)} of ${inr(p.value)} received"><i style="width:${p.value ? Math.min(100, p.paid / p.value * 100) : 0}%"></i></div></div><div style="text-align:right">${badge(p.status, PST_LABEL)}<small style="display:block;margin-top:4px">${inr(p.paid)} / ${inr(p.value)}</small></div></div>`).join('')}</div>` : '<p class="note">No projects yet.</p>'}</div>
          <div class="card"><h3>Payments</h3>${c.payments.length ? `<div class="table-wrap" style="border:0"><table><thead><tr><th>Date</th><th>Project</th><th>Method</th><th class="num">Amount</th>${ADMIN ? '<th></th>' : ''}</tr></thead><tbody>${c.payments.map(p => `<tr><td>${fmtDate(p.paid_on)}</td><td>${esc(p.project)}<small>${esc(p.note || '')}</small></td><td>${esc(p.method || '')}</td><td class="num"><b>${inr(p.amount)}</b></td>${ADMIN ? `<td><button class="icon-btn" data-delpay="${p.id}">Delete</button></td>` : ''}</tr>`).join('')}</tbody></table></div>` : '<p class="note">No payments recorded yet. Open a project to add one.</p>'}</div>
        </div>
        <div class="stack">
          <div class="card"><h3>Add a note</h3><form id="cn" novalidate><div class="field"><textarea name="body" placeholder="e.g. Sent final invoice. Will pay the balance on the 10th."></textarea></div><button class="btn" type="submit">Save note</button></form></div>
          <div class="card"><h3>History</h3><ul class="timeline">${c.activities.map(a => `<li class="k-${a.kind}"><p>${esc(a.body)}</p><small>${esc(a.user_name || 'System')} · ${ago(a.created_at)}</small></li>`).join('')}</ul></div>
          ${c.gstin || c.address || c.notes ? `<div class="card"><h3>Details</h3><div class="kv">${[['GSTIN', c.gstin], ['Address', c.address], ['Notes', c.notes]].filter(r => r[1]).map(([k, v]) => `<span>${k}</span><div style="white-space:pre-wrap">${esc(v)}</div>`).join('')}</div></div>` : ''}
          ${ADMIN ? `<button class="btn btn--danger" id="delC" style="justify-self:start">Delete client</button>` : ''}
        </div>
      </div>`;
    $('#editC').onclick = () => clientForm(c);
    $('#addP').onclick = () => newProject({ client_id: c.id });
    $$('[data-p]', view).forEach(el => el.onclick = () => location.hash = `#/projects/${el.dataset.p}`);
    $$('[data-delpay]', view).forEach(x => x.onclick = async () => { if (!confirm('Delete this payment?')) return; await api(`/crm/payments/${x.dataset.delpay}`, { method: 'DELETE' }); toast('Payment deleted.'); reload(); });
    const cn = $('#cn'); cn.onsubmit = e => { e.preventDefault(); submit(cn, async () => { await api(`/crm/clients/${id}/activities`, { body: formData(cn) }); toast('Note saved.'); reload(); }); };
    const dc = $('#delC'); dc && (dc.onclick = async () => { if (!confirm(`Delete ${c.name} with all projects and payments? This can't be undone.`)) return; await api(`/crm/clients/${id}`, { method: 'DELETE' }); toast('Client deleted.'); location.hash = '#/clients'; });
  }
  /* ================= PROJECTS ================= */
  // a starting work list for each service; edit it freely in the form
  const WORK = {
    'Business websites': ['Domain and hosting', 'Home page design approved', 'All pages built', 'Content and photos from client', 'Contact form, call and WhatsApp buttons', 'Mobile check on real phones', 'SEO basics: titles, sitemap, Search Console', 'Google Business Profile linked', 'Go live', 'Handover and training'],
    'E-commerce stores': ['Domain and hosting', 'Store design approved', 'Product catalogue uploaded', 'Payment gateway', 'Shipping setup', 'Order emails and WhatsApp updates', 'Test orders', 'Go live', 'Handover and training'],
    'Custom web apps and SaaS': ['Requirements signed off', 'Screens designed and approved', 'Build', 'Testing with the client', 'Deploy to the server', 'Training and handover'],
    'ERP and CRM software': ['Requirements signed off', 'Screens designed and approved', 'Build', 'Data import', 'Testing with the client', 'Deploy', 'Staff training'],
    'SEO and local search': ['Site audit', 'Keyword list approved', 'On-page fixes', 'Google Business Profile optimised', 'Local listings', 'Monthly report'],
    'WhatsApp and business automation': ['Meta business and number connected', 'Display name approved', 'Templates approved', 'Chatbot or flow built', 'Team trained'],
    'UI/UX design': ['Brief', 'Wireframes', 'Designs', 'Revisions', 'Final files handed over'],
    'Hosting, maintenance and security': ['Hosting set up', 'SSL', 'Backups', 'Monthly check'],
  };
  const PLANS = { half: 'Advance 50% · on delivery 50%', thirds: 'Advance 40% · design 40% · go live 20%', full: 'Full payment now', none: 'No plan yet', custom: 'Custom' };
  const planFrom = (k, value, due) => { const v = Number(value) || 0, r = n => Math.round(v * n);
    return k === 'half' ? [{ label: 'Advance', amount: r(.5), due_date: today() }, { label: 'On delivery', amount: v - r(.5), due_date: due || '' }]
      : k === 'thirds' ? [{ label: 'Advance', amount: r(.4), due_date: today() }, { label: 'Design approval', amount: r(.4), due_date: '' }, { label: 'Go live', amount: v - 2 * r(.4), due_date: due || '' }]
      : k === 'full' ? [{ label: 'Full payment', amount: v, due_date: today() }] : []; };
  const METHODS = ['UPI', 'Bank transfer', 'Cash', 'Cheque', 'Card', 'Razorpay'];
  const methodOpts = sel => METHODS.map(m => `<option${m === sel ? ' selected' : ''}>${m}</option>`).join('');
  const PLAN_ST = { paid: ['Paid', 'b-won'], part: ['Part paid', 'b-in_progress'], overdue: ['Overdue', 'b-bad'], due: ['Due today', 'b-on_hold'], upcoming: ['Upcoming', 'b-planning'] };
  // editable plan rows, used by New project and Edit plan
  function planEditor(box, rows, value) {
    const summary = () => { const sum = rows.reduce((a, r) => a + (Number(String(r.amount).replace(/[,₹\s]/g, '')) || 0), 0), v = Number(value()) || 0, el = $('[data-sum]', box); if (!el) return;
      el.innerHTML = rows.length ? `Plan ${inr(sum)} of ${inr(v)}${v && sum !== v ? ` · <b class="${sum > v ? 'due' : 'today'}">${sum > v ? inr(sum - v) + ' more than the price' : inr(v - sum) + ' not in the plan'}</b>` : ''}` : 'No instalments. The whole balance counts as due once the project is live.'; };
    const draw = () => {
      box.innerHTML = `${rows.map((r, i) => `<div class="plan-row" data-i="${i}"><input class="input" data-f="label" value="${esc(r.label)}" placeholder="e.g. Advance" aria-label="Instalment"><input class="input" data-f="amount" inputmode="numeric" value="${r.amount ?? ''}" placeholder="₹" aria-label="Amount"><input class="input" type="date" data-f="due_date" value="${r.due_date || ''}" aria-label="Due date"><button type="button" class="icon-btn" data-rm="${i}" aria-label="Remove">×</button></div>`).join('')}
        <div class="row-b"><button type="button" class="btn btn--ghost btn--sm" data-add>${svg('plus')}Add instalment</button><span class="note" data-sum></span></div>`;
      $$('[data-f]', box).forEach(inp => inp.oninput = () => { rows[+inp.closest('[data-i]').dataset.i][inp.dataset.f] = inp.value; summary(); });
      $$('[data-rm]', box).forEach(b => b.onclick = () => { rows.splice(+b.dataset.rm, 1); draw(); });
      $('[data-add]', box).onclick = () => { const sum = rows.reduce((a, r) => a + (Number(r.amount) || 0), 0); rows.push({ label: '', amount: Math.max(0, (Number(value()) || 0) - sum) || '', due_date: '' }); draw(); $(`[data-i="${rows.length - 1}"] [data-f="label"]`, box).focus(); };
      summary();
    };
    draw();
    return { rows: () => rows.map(r => ({ ...r, amount: String(r.amount).replace(/[,₹\s]/g, '') })).filter(r => r.label && Number(r.amount)), redraw: summary, set: r => { rows = r; draw(); } };
  }

  async function newProject(pre = {}) {
    const cl = await api('/crm/clients');
    const b = openDrawer('New project', 'Client, the work to do, the price and how it gets paid. Everything can be changed later.', `
      <form id="np" novalidate>
        <div class="sect"><h3>Client</h3>
          <div class="field"><select name="client_id" id="npC"><option value="">+ New client</option>${cl.map(c => `<option value="${c.id}"${String(c.id) === String(pre.client_id) ? ' selected' : ''}>${esc(c.name)}${c.company && c.company !== c.name ? ' · ' + esc(c.company) : ''}</option>`).join('')}</select></div>
          <div id="npNew"><div class="grid3"><div class="field"><label>Client or business name</label><input name="client_name" placeholder="e.g. Arch Inch"></div><div class="field"><label>Contact person / business</label><input name="client_company"></div><div class="field"><label>Mobile</label><input name="client_phone" type="tel" inputmode="tel"></div></div></div></div>
        <div class="sect"><h3>Project</h3>
          <div class="grid2"><div class="field"><label>Title</label><input name="title" required placeholder="e.g. Website + Google Business Profile"></div><div class="field"><label>Service</label><select name="service" id="npS"><option value="">Other</option>${SERVICES.map(s => `<option>${s}</option>`).join('')}</select></div></div>
          <div class="grid3"><div class="field"><label>Total price (₹)</label><input name="value" id="npV" inputmode="numeric" required placeholder="e.g. 25000"></div><div class="field"><label>Start</label><input name="start_date" type="date" value="${today()}"></div><div class="field"><label>Deadline</label><input name="due_date" id="npD" type="date"></div></div>
          <div class="field"><label>Work to do <span class="note">(one per line; you tick these off as you go)</span></label><textarea name="tasks" id="npT" rows="7" placeholder="Domain and hosting&#10;Home page design&#10;Go live"></textarea></div></div>
        <div class="sect"><h3>How it gets paid</h3>
          <div class="field"><select id="npPlan">${Object.entries(PLANS).map(([k, v]) => `<option value="${k}"${k === 'half' ? ' selected' : ''}>${v}</option>`).join('')}</select></div>
          <div id="npRows"></div>
          <div class="grid3" style="margin-top:14px"><div class="field"><label>Advance received now (₹)</label><input name="advance" id="npA" inputmode="numeric" placeholder="0"></div><div class="field"><label>Paid by</label><select name="method">${methodOpts('UPI')}</select></div><div class="field"><label>On</label><input name="paid_on" type="date" value="${today()}"></div></div></div>
        <button class="btn btn--block" type="submit">Create project</button>
      </form>`);
    const f = $('#np', b), sel = $('#npC', b), V = () => $('#npV', b).value.replace(/[,₹\s]/g, '');
    const showNew = () => { $('#npNew', b).hidden = !!sel.value; }; sel.onchange = showNew; showNew();
    let touched = false; $('#npT', b).oninput = () => touched = true;
    $('#npS', b).onchange = e => { if (!touched || !$('#npT', b).value.trim()) { $('#npT', b).value = (WORK[e.target.value] || []).join('\n'); touched = false; } };
    const pe = planEditor($('#npRows', b), [], V);
    const applyPlan = () => { const k = $('#npPlan', b).value; if (k !== 'custom') pe.set(planFrom(k, V(), $('#npD', b).value)); else pe.redraw(); };
    $('#npPlan', b).onchange = applyPlan; $('#npV', b).onchange = () => { if ($('#npPlan', b).value !== 'custom') applyPlan(); else pe.redraw(); }; $('#npD', b).onchange = () => { if ($('#npPlan', b).value !== 'custom') applyPlan(); };
    $('#npRows', b).addEventListener('input', () => $('#npPlan', b).value = 'custom');
    applyPlan();
    f.onsubmit = e => { e.preventDefault(); submit(f, async () => {
      const d = formData(f); d.value = V(); d.plan = pe.rows();
      if (!d.value) throw new Error('Enter the total price.');
      const r = await api('/crm/projects', { body: d }); toast('Project created.'); closeDrawer(); location.hash = `#/projects/${r.id}`; if (location.hash === `#/projects/${r.id}`) reload();
    }); };
  }

  function projectForm(p) {
    const b = openDrawer(`Edit ${p.title}`, '', `<form class="sect" id="pf" novalidate>
      <div class="grid2"><div class="field"><label>Title</label><input name="title" required value="${esc(p.title || '')}"></div><div class="field"><label>Service</label><input name="service" list="svcList2" value="${esc(p.service || '')}"><datalist id="svcList2">${SERVICES.map(s => `<option value="${s}">`).join('')}</datalist></div></div>
      <div class="grid3"><div class="field"><label>Total price (₹)</label><input name="value" inputmode="numeric" value="${p.value ?? ''}"></div><div class="field"><label>Status</label><select name="status">${opts(PST_LABEL, p.status || 'planning')}</select></div><div class="field"><label>Owner</label><select name="owner_id">${userOpts(p.owner_id ?? ME.id)}</select></div></div>
      <div class="grid2"><div class="field"><label>Start</label><input name="start_date" type="date" value="${p.start_date || ''}"></div><div class="field"><label>Deadline</label><input name="due_date" type="date" value="${p.due_date || ''}"></div></div>
      <div class="grid2"><div class="field"><label>Website / link</label><input name="link" value="${esc(p.link || '')}" placeholder="https://"></div><div class="field"><label>Domain</label><input name="domain" value="${esc(p.domain || '')}" placeholder="example.in"></div></div>
      <div class="grid2"><div class="field"><label>Domain / hosting renewal on</label><input name="renewal_date" type="date" value="${p.renewal_date || ''}"></div><div class="field"><label>Renewal charge (₹)</label><input name="renewal_amount" inputmode="numeric" value="${p.renewal_amount ?? ''}"></div></div>
      <div class="field"><label>Notes</label><textarea name="notes" rows="5">${esc(p.notes || '')}</textarea></div>
      <div class="actions"><button class="btn" type="submit">Save project</button>${ADMIN ? '<button class="btn btn--danger" type="button" id="delP">Delete project</button>' : ''}</div></form>`);
    const f = $('#pf', b);
    f.onsubmit = e => { e.preventDefault(); submit(f, async () => { await api(`/crm/projects/${p.id}`, { method: 'PUT', body: formData(f) }); toast('Project saved.'); closeDrawer(); reload(); }); };
    const d = $('#delP', b); d && (d.onclick = async () => { if (!confirm(`Delete "${p.title}" with its work list, payments and expenses? This can't be undone.`)) return; await api(`/crm/projects/${p.id}`, { method: 'DELETE' }); toast('Project deleted.'); closeDrawer(); location.hash = '#/projects'; });
  }

  async function projects(arg) {
    if (arg && arg !== 'due') return projectPage(arg);
    const st = arg === 'due' ? 'due' : sessionStorage.getItem('wwi-pst') ?? 'active';
    view.innerHTML = `<div class="top"><div><h1>Projects</h1><div class="sub" id="psub">Every job, how far the work is, and what is still to be collected.</div></div>
      <div class="tools"><input class="input" id="pq" type="search" placeholder="Search project, client, domain"><select class="input" id="pst"><option value="active"${st === 'active' ? ' selected' : ''}>Active</option><option value="due"${st === 'due' ? ' selected' : ''}>Money still due</option><option value=""${!st ? ' selected' : ''}>All projects</option>${opts(PST_LABEL, st)}</select><button class="btn" id="newP">${svg('plus')}New project</button></div></div><div id="pv"></div>`;
    $('#newP').onclick = () => newProject();
    const load = async () => {
      const s = $('#pst').value, qq = $('#pq').value.trim(); sessionStorage.setItem('wwi-pst', s);
      const list = await api('/crm/projects?' + new URLSearchParams({ ...(s === 'active' ? { active: 1 } : s === 'due' ? { due: 1 } : s ? { status: s } : {}), ...(qq ? { q: qq } : {}) }));
      const live = list.filter(p => p.status !== 'cancelled'), sum = k => live.reduce((a, p) => a + (p[k] || 0), 0);
      $('#psub').innerHTML = list.length ? `${list.length} project${list.length === 1 ? '' : 's'} · ${inr(sum('value'))} total · ${inr(sum('paid'))} received · <b${sum('overdue') ? ' class="due"' : ''}>${inr(sum('balance'))} to collect</b>` : 'Every job, how far the work is, and what is still to be collected.';
      $('#pv').innerHTML = list.length ? `<div class="table-wrap"><table class="ptab"><thead><tr><th>Project</th><th>Status</th><th style="min-width:150px">Work</th><th>Deadline</th><th class="num">Price</th><th class="num">Received</th><th class="num">To collect</th></tr></thead><tbody>
        ${list.map(p => `<tr class="click" data-id="${p.id}"><td><b>${esc(p.title)}</b><small>${esc(p.client)}${p.service ? ' · ' + esc(p.service) : ''}</small></td><td>${badge(p.status, PST_LABEL)}</td><td>${workBar(p)}</td>
          <td>${p.due_date ? (p.due_date < today() && ['planning', 'in_progress', 'review'].includes(p.status) ? `<span class="due">${fmtDate(p.due_date)}</span>` : fmtDate(p.due_date)) : '<span class="note">—</span>'}</td>
          <td class="num">${inr(p.value)}</td><td class="num">${inr(p.paid)}<small>${pct(p.paid, p.value)}%</small></td>
          <td class="num">${p.balance > 0 ? `<b${p.overdue ? ' class="due"' : ''}>${inr(p.balance)}</b><small>${p.overdue ? inr(p.overdue) + ' overdue' : p.next?.due_date ? 'next ' + fmtDate(p.next.due_date) : ''}</small>` : '<span class="badge b-won">Paid</span>'}</td></tr>`).join('')}</tbody></table></div>`
        : `<div class="card empty"><b>${qq || s ? 'No projects match.' : 'No projects yet.'}</b>${qq || s ? 'Try another search or filter.' : 'Start one with New project: client, work list, price and payment plan in one go.'}</div>`;
      $$('tr.click', view).forEach(r => r.onclick = () => location.hash = `#/projects/${r.dataset.id}`);
    };
    let t; $('#pq').oninput = () => { clearTimeout(t); t = setTimeout(load, 250); };
    $('#pst').onchange = load;
    await load();
  }

  async function projectPage(id) {
    const p = await api(`/crm/projects/${id}`), c = p.client;
    const open = ['planning', 'in_progress', 'review'].includes(p.status), allDone = p.tasks_total && p.tasks_done === p.tasks_total;
    const nextDue = p.plan.find(i => i.state !== 'paid'), payDefault = nextDue ? nextDue.left : p.balance;
    const profit = p.paid - p.spent;
    view.innerHTML = `
      <div class="top"><div><div class="sub"><a href="#/projects">Projects</a> / <a href="#/clients/${c.id}">${esc(c.name)}</a></div><h1>${esc(p.title)}</h1>
          <div class="sub pst-row"><select class="pst-sel b-${p.status}" id="pSt" aria-label="Status">${opts(PST_LABEL, p.status)}</select>${p.service ? `<span>${esc(p.service)}</span>` : ''}${p.due_date ? `<span>Deadline ${open && p.due_date < today() ? `<b class="due">${fmtDate(p.due_date)}</b>` : fmtDate(p.due_date)}</span>` : ''}${p.link ? `<a href="${esc(/^https?:/.test(p.link) ? p.link : 'https://' + p.link)}" target="_blank" rel="noopener">${esc(p.link.replace(/^https?:\/\//, ''))}</a>` : ''}</div></div>
        <div class="tools">${c.phone ? `<a class="btn btn--ghost" href="tel:+91${c.phone}">${svg('phone')}Call</a><a class="btn btn--wa" target="_blank" rel="noopener" href="${wa(c.phone, `Hello ${first(c.name)}, this is ${first(ME.name)} from Web Works India.`)}">WhatsApp</a>` : ''}<button class="btn btn--ghost" id="editP">Edit</button></div></div>
      ${allDone && open ? `<div class="banner"><b>All work is done.</b> Mark the project live?<button class="btn btn--sm" id="goLive">Mark live</button></div>` : ''}
      <div class="stats">
        <div class="stat"><span>Price</span><b>${inr(p.value)}</b><small>${p.planned && p.planned !== p.value ? `plan covers ${inr(p.planned)}` : p.plan.length ? `${p.plan.length} instalment${p.plan.length === 1 ? '' : 's'}` : 'no payment plan'}</small></div>
        <div class="stat"><span>Received</span><b>${inr(p.paid)}</b><div class="pbar pbar--ok"><i style="width:${pct(p.paid, p.value)}%"></i></div></div>
        <div class="stat${p.overdue ? ' stat--bad' : p.balance ? ' stat--hot' : ''}"><span>To collect</span><b>${inr(p.balance)}</b><small>${p.overdue ? `${inr(p.overdue)} overdue` : nextDue?.due_date ? `next ${inr(nextDue.left)} · ${fmtDate(nextDue.due_date)}` : p.balance ? 'no due date' : 'fully paid'}</small></div>
        <div class="stat"><span>Work done</span><b>${p.progress ?? 0}%</b><small>${p.tasks_done} of ${p.tasks_total} items</small></div>
        <div class="stat"><span>Profit so far</span><b${profit < 0 ? ' class="due"' : ''}>${inr(profit)}</b><small>${inr(p.spent)} spent</small></div>
      </div>
      <div class="dash">
        <div class="stack">
          <div class="card"><div class="card-h"><h3>Work</h3><span class="note">${p.tasks_done}/${p.tasks_total} done</span></div>
            ${p.tasks_total ? `<div class="pbar pbar--big"><i style="width:${p.progress}%"></i></div>` : ''}
            <ul class="chk">${p.tasks.map(t => `<li class="${t.done ? 'done' : ''}" data-t="${t.id}"><label><input type="checkbox"${t.done ? ' checked' : ''}><span>${esc(t.title)}</span></label>${t.done ? `<small>${ago(t.done_at)}</small>` : t.due_date ? `<small>${dueTag(t.due_date)}</small>` : ''}<button class="icon-btn" data-tdel title="Remove" aria-label="Remove">×</button></li>`).join('')}</ul>
            <form id="tAdd" class="tadd" novalidate><textarea name="titles" rows="1" placeholder="Add work, one per line"></textarea><input type="date" name="due_date" title="Due by (optional)" aria-label="Due by"><button class="btn btn--ghost btn--sm" type="submit">Add</button></form></div>
          <div class="card"><div class="card-h"><h3>Payment plan</h3><button class="btn btn--ghost btn--sm" id="planEd">${p.plan.length ? 'Edit plan' : 'Set a plan'}</button></div>
            ${p.plan.length ? `<div class="plan">${p.plan.map(i => `<div class="plan-i plan-i--${i.state}"><div class="grow"><b>${esc(i.label)}</b><small>${i.due_date ? (i.state === 'paid' ? fmtDate(i.due_date) : dueTag(i.due_date)) : 'no date'}</small></div>
                <div class="num"><b>${inr(i.amount)}</b>${i.state === 'part' || (i.state !== 'paid' && i.covered) ? `<small>${inr(i.left)} left</small>` : ''}</div><span class="badge ${PLAN_ST[i.state][1]}">${PLAN_ST[i.state][0]}</span>
                ${i.state !== 'paid' && c.phone && (i.state === 'overdue' || i.state === 'due' || i === nextDue) ? `<a class="btn btn--wa btn--sm" target="_blank" rel="noopener" href="${wa(c.phone, remindText(c.name, p.title, i.left, i.label, i.due_date))}">Remind</a>` : ''}</div>`).join('')}</div>`
              : `<p class="note">No instalments yet. ${p.balance && c.phone ? `<a target="_blank" rel="noopener" href="${wa(c.phone, remindText(c.name, p.title, p.balance))}">Send a reminder for ${inr(p.balance)}</a>` : ''}</p>`}
            <form id="planF" hidden><div id="planRows"></div><div class="actions" style="margin-top:10px"><button class="btn btn--sm" type="submit">Save plan</button><button class="btn btn--ghost btn--sm" type="button" id="planX">Cancel</button></div></form></div>
          <div class="card"><div class="card-h"><h3>Payments received</h3></div>
            <form id="payF" class="payf" novalidate><input class="input" name="amount" inputmode="numeric" value="${payDefault || ''}" placeholder="₹ amount" aria-label="Amount"><input class="input" type="date" name="paid_on" value="${today()}" aria-label="Date"><select class="input" name="method" aria-label="Method">${methodOpts('UPI')}</select><input class="input" name="note" placeholder="${esc(nextDue?.label || 'Note')}" value="${esc(nextDue?.label || '')}" aria-label="Note"><button class="btn" type="submit">Add payment</button></form>
            ${p.payments.length ? `<div class="table-wrap" style="border:0;margin-top:12px"><table><tbody>${p.payments.map(x => `<tr><td>${fmtDate(x.paid_on)}<small>${esc(x.method || '')}</small></td><td>${esc(x.note || '')}</td><td class="num"><b class="ok">${inr(x.amount)}</b></td><td class="num"><a class="icon-btn" href="/api/crm/payments/${x.id}/receipt" target="_blank" rel="noopener">Receipt</a>${c.phone ? `<a class="icon-btn" target="_blank" rel="noopener" href="${wa(c.phone, `Hello ${first(c.name)}, thank you! We have received ${inr(x.amount)} for "${p.title}" on ${fmtDate(x.paid_on)}.${p.balance ? ` Balance: ${inr(p.balance)}.` : ' The project is fully paid.'} – Web Works India`)}">Thank</a>` : ''}${ADMIN ? `<button class="icon-btn" data-pdel="${x.id}">Delete</button>` : ''}</td></tr>`).join('')}</tbody></table></div>` : '<p class="note" style="margin-top:10px">Nothing received yet.</p>'}</div>
        </div>
        <div class="stack">
          <div class="card"><div class="card-h"><h3>Client</h3><a class="note" href="#/clients/${c.id}">Open →</a></div><div class="kv">${[['Name', c.name], ['Business', c.company], ['Mobile', c.phone && '+91 ' + c.phone], ['Email', c.email], ['GSTIN', c.gstin]].filter(r => r[1]).map(([k, v]) => `<span>${k}</span><div>${esc(v)}</div>`).join('')}</div></div>
          <div class="card"><div class="card-h"><h3>Details</h3><button class="btn btn--ghost btn--sm" id="editP2">Edit</button></div><div class="kv">${[['Start', fmtDate(p.start_date)], ['Deadline', fmtDate(p.due_date)], ['Owner', p.owner], ['Domain', p.domain], ['Renewal', p.renewal_date && fmtDate(p.renewal_date) + (p.renewal_amount ? ' · ' + inr(p.renewal_amount) : '')], ['Notes', p.notes]].filter(r => r[1]).map(([k, v]) => `<span>${k}</span><div style="white-space:pre-wrap">${esc(v)}</div>`).join('') || '<span>Nothing yet</span><div></div>'}</div></div>
          <div class="card"><div class="card-h"><h3>Expenses</h3><span class="note">${inr(p.spent)}</span></div>
            <form id="expF" class="payf payf--3" novalidate><input class="input" name="what" placeholder="Domain, hosting, freelancer…" aria-label="What for"><input class="input" name="amount" inputmode="numeric" placeholder="₹" aria-label="Amount"><button class="btn btn--ghost" type="submit">Add</button></form>
            ${p.expenses.length ? `<div class="list" style="margin-top:10px">${p.expenses.map(e => `<div class="item item--flat"><div class="grow"><b>${esc(e.what)}</b><small>${fmtDate(e.spent_on)}</small></div><b>${inr(e.amount)}</b><button class="icon-btn" data-edel="${e.id}" aria-label="Remove">×</button></div>`).join('')}</div>` : ''}</div>
          <div class="card"><h3>History</h3><form id="pn" novalidate class="tadd"><textarea name="body" rows="1" placeholder="Add a note, e.g. client wants a blue theme"></textarea><button class="btn btn--ghost btn--sm" type="submit">Save</button></form>
            <ul class="timeline" style="margin-top:12px">${p.activities.map(a => `<li class="k-${a.kind}"><p>${esc(a.body)}</p><small>${esc(a.user_name || 'System')} · ${ago(a.created_at)}</small></li>`).join('')}</ul></div>
        </div>
      </div>`;
    const go = async (fn, msg) => { try { await fn(); msg && toast(msg); reload(); } catch (x) { toast(x.message, 1); } };
    $('#editP').onclick = $('#editP2').onclick = () => projectForm(p);
    $('#pSt').onchange = e => go(() => api(`/crm/projects/${id}/status`, { method: 'PATCH', body: { status: e.target.value } }), 'Status changed.');
    const gl = $('#goLive'); gl && (gl.onclick = () => go(() => api(`/crm/projects/${id}/status`, { method: 'PATCH', body: { status: 'live' } }), 'Marked live.'));
    $$('.chk li', view).forEach(li => {
      $('input', li).onchange = e => go(async () => { const r = await api(`/crm/tasks/${li.dataset.t}`, { method: 'PATCH', body: { done: e.target.checked } }); if (r.moved) toast('Work started: moved to In progress.'); });
      $('[data-tdel]', li).onclick = () => { if (confirm('Remove this work item?')) go(() => api(`/crm/tasks/${li.dataset.t}`, { method: 'DELETE' })); };
    });
    const tf = $('#tAdd'), ta = $('textarea', tf);
    ta.oninput = () => { ta.rows = Math.min(8, ta.value.split('\n').length); };
    ta.onkeydown = e => { if (e.key === 'Enter' && !e.shiftKey && !ta.value.includes('\n')) { e.preventDefault(); tf.requestSubmit(); } };
    tf.onsubmit = e => { e.preventDefault(); if (!ta.value.trim()) return; go(() => api(`/crm/projects/${id}/tasks`, { body: formData(tf) })); };
    let pe;
    $('#planEd').onclick = () => { $('#planF').hidden = false; $('#planEd').hidden = true; pe = planEditor($('#planRows'), p.plan.length ? p.plan.map(i => ({ label: i.label, amount: i.amount, due_date: i.due_date || '' })) : planFrom('half', p.value, p.due_date), () => p.value); };
    $('#planX').onclick = () => { $('#planF').hidden = true; $('#planEd').hidden = false; };
    $('#planF').onsubmit = e => { e.preventDefault(); go(() => api(`/crm/projects/${id}/plan`, { method: 'PUT', body: { plan: pe.rows() } }), 'Plan saved.'); };
    const pf = $('#payF'); pf.onsubmit = e => { e.preventDefault(); const d = formData(pf); if (!Number(String(d.amount).replace(/[,₹\s]/g, ''))) return toast('Enter the amount received.', 1); go(() => api(`/crm/projects/${id}/payments`, { body: d }), 'Payment added.'); };
    $$('[data-pdel]', view).forEach(x => x.onclick = () => { if (confirm('Delete this payment?')) go(() => api(`/crm/payments/${x.dataset.pdel}`, { method: 'DELETE' }), 'Payment deleted.'); });
    const ef = $('#expF'); ef.onsubmit = e => { e.preventDefault(); go(() => api(`/crm/projects/${id}/expenses`, { body: formData(ef) }), 'Expense added.'); };
    $$('[data-edel]', view).forEach(x => x.onclick = () => { if (confirm('Remove this expense?')) go(() => api(`/crm/expenses/${x.dataset.edel}`, { method: 'DELETE' })); });
    const pn = $('#pn'); pn.onsubmit = e => { e.preventDefault(); if (!$('textarea', pn).value.trim()) return; go(() => api(`/crm/projects/${id}/notes`, { body: formData(pn) })); };
  }

  /* ================= PAYMENTS ================= */
  async function payments() {
    const list = await api('/crm/payments'), months = [...new Set(list.map(p => p.paid_on.slice(0, 7)))];
    const mName = k => new Date(k + '-01T00:00:00').toLocaleDateString('en-IN', { month: 'long', year: 'numeric' });
    const sel = sessionStorage.getItem('wwi-pm') || '';
    view.innerHTML = `<div class="top"><div><h1>Payments</h1><div class="sub" id="pmS"></div></div><div class="tools"><select class="input" id="pm"><option value="">All months</option>${months.map(k => `<option value="${k}"${k === sel ? ' selected' : ''}>${mName(k)}</option>`).join('')}</select>${ADMIN ? '<a class="btn btn--ghost" href="/api/crm/export/payments">Download CSV</a>' : ''}</div></div><div id="pmv"></div>`;
    const draw = () => {
      const k = $('#pm').value; sessionStorage.setItem('wwi-pm', k);
      const rows = k ? list.filter(p => p.paid_on.startsWith(k)) : list, tot = rows.reduce((a, p) => a + p.amount, 0);
      const thisM = list.filter(p => p.paid_on.slice(0, 7) === today().slice(0, 7)).reduce((a, p) => a + p.amount, 0);
      $('#pmS').textContent = k ? `${inr(tot)} received in ${mName(k)} · ${rows.length} payment${rows.length === 1 ? '' : 's'}` : `${inr(tot)} received in all · ${inr(thisM)} this month`;
      $('#pmv').innerHTML = rows.length ? `<div class="table-wrap"><table><thead><tr><th>Date</th><th>Client</th><th>Project</th><th>Method</th><th class="num">Amount</th><th></th></tr></thead><tbody>
        ${rows.map(p => `<tr class="click" data-p="${p.project_id}"><td>${fmtDate(p.paid_on)}</td><td><b>${esc(p.client)}</b></td><td>${esc(p.project)}<small>${esc(p.note || '')}</small></td><td>${esc(p.method || '')}</td><td class="num"><b>${inr(p.amount)}</b></td><td class="num"><a class="icon-btn" href="/api/crm/payments/${p.id}/receipt" target="_blank" rel="noopener" onclick="event.stopPropagation()">Receipt</a></td></tr>`).join('')}</tbody></table></div>` : '<div class="card empty"><b>No payments yet.</b>Add payments from a project page.</div>';
      $$('tr.click', view).forEach(r => r.onclick = () => location.hash = `#/projects/${r.dataset.p}`);
    };
    $('#pm').onchange = draw; draw();
  }

  /* ================= TEAM ================= */
  async function team() {
    const list = await api('/crm/users');
    view.innerHTML = `<div class="top"><div><h1>Team</h1><div class="sub">Give each person their own login. Admins can delete records and see this page.</div></div><div class="tools"><button class="btn" id="addU">${svg('plus')}Add team member</button></div></div>
      <div class="table-wrap"><table><thead><tr><th>Name</th><th>Role</th><th class="num">Open leads</th><th>Status</th><th></th></tr></thead><tbody>
      ${list.map(u => `<tr data-id="${u.id}"><td><b>${esc(u.name)}</b><small>${esc(u.email)}${u.phone ? ' · ' + esc(u.phone) : ''}</small></td><td>${u.role === 'admin' ? 'Admin' : 'Team member'}</td><td class="num">${u.open_leads}</td><td>${u.active ? '<span class="badge b-won">Active</span>' : '<span class="badge">Paused</span>'}</td>
        <td style="text-align:right">${u.id === ME.id ? '<span class="note">You</span>' : `<button class="icon-btn" data-a="reset">Reset password</button><button class="icon-btn" data-a="role">${u.role === 'admin' ? 'Make team member' : 'Make admin'}</button><button class="icon-btn" data-a="active">${u.active ? 'Pause' : 'Reactivate'}</button>`}</td></tr>`).join('')}</tbody></table></div>`;
    const showPass = (title, name, email, pass) => openDrawer(title, '', `<div class="sect"><p>Share these login details with ${esc(name)}. The password is shown only once.</p><div class="kv"><span>Login page</span><div>${location.origin}/crm/</div><span>Email</span><div>${esc(email)}</div></div><div class="temp">${esc(pass)}</div><p class="note">They can change it from Settings after logging in.</p></div>`);
    $('#addU').onclick = () => {
      const b = openDrawer('Add team member', '', `<form class="sect" id="uf" novalidate><div class="grid2"><div class="field"><label>Name</label><input name="name" required></div><div class="field"><label>Email</label><input name="email" type="email" required></div></div>
        <div class="grid2"><div class="field"><label>Mobile <span class="note">(optional)</span></label><input name="phone" type="tel"></div><div class="field"><label>Role</label><select name="role"><option value="staff">Team member</option><option value="admin">Admin</option></select></div></div>
        <button class="btn" type="submit">Create login</button></form>`);
      const f = $('#uf', b); f.onsubmit = e => { e.preventDefault(); submit(f, async () => { const d = formData(f); const r = await api('/crm/users', { body: d }); META = await api('/crm/meta'); showPass('Login created', d.name, d.email, r.password); reload(); }); };
    };
    $$('tr[data-id]', view).forEach(r => r.addEventListener('click', async e => {
      const a = e.target.closest('[data-a]')?.dataset.a; if (!a) return;
      const u = list.find(x => String(x.id) === r.dataset.id);
      try {
        if (a === 'reset') { if (!confirm(`Create a new password for ${u.name}? Their old one stops working.`)) return; const x = await api(`/crm/users/${u.id}/reset`, { method: 'POST' }); showPass('New password', u.name, u.email, x.password); }
        if (a === 'role') { await api(`/crm/users/${u.id}`, { method: 'PATCH', body: { role: u.role === 'admin' ? 'staff' : 'admin' } }); toast('Role changed.'); reload(); }
        if (a === 'active') { if (u.active && !confirm(`Pause ${u.name}? They won't be able to log in.`)) return; await api(`/crm/users/${u.id}`, { method: 'PATCH', body: { active: !u.active } }); toast(u.active ? 'Account paused.' : 'Account reactivated.'); META = await api('/crm/meta'); reload(); }
      } catch (x) { toast(x.message, 1); }
    }));
  }

  /* ================= SETTINGS ================= */
  async function settings() {
    view.innerHTML = `<div class="top"><div><h1>Settings</h1><div class="sub">${esc(ME.name)} · ${esc(ME.email)}</div></div></div>
      <div class="dash"><div class="card"><h3>Change password</h3><form id="pw" novalidate style="max-width:420px">
        <div class="field"><label>Current password</label><input name="current" type="password" autocomplete="current-password"></div>
        <div class="field"><label>New password</label><input name="next" type="password" autocomplete="new-password" minlength="8"></div>
        <button class="btn" type="submit">Change password</button></form></div>
      ${ADMIN ? `<div class="card"><h3>Download your data</h3><p class="note" style="margin-top:-6px">CSV files open in Excel or Google Sheets.</p><div class="actions"><a class="btn btn--ghost" href="/api/crm/export/leads">Leads</a><a class="btn btn--ghost" href="/api/crm/export/clients">Clients</a><a class="btn btn--ghost" href="/api/crm/export/projects">Projects</a><a class="btn btn--ghost" href="/api/crm/export/payments">Payments</a><a class="btn btn--ghost" href="/api/crm/export/expenses">Expenses</a></div></div>` : ''}</div>`;
    const f = $('#pw'); f.onsubmit = e => { e.preventDefault(); submit(f, async () => { await api('/me/password', { method: 'PUT', body: formData(f) }); f.reset(); toast('Password changed.'); }); };
  }

  route();
})();
