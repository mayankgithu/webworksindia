// Projects: the work (task checklist), the money (payment plan, payments, expenses) and the overview that ties them together.
// Everything here sits behind the CRM login (the router passed in already runs auth()).
const PROJECT_STATUS = ['planning', 'in_progress', 'review', 'live', 'on_hold', 'cancelled'];
const ACTIVE = ['planning', 'in_progress', 'review'];
const METHODS = ['UPI', 'Bank transfer', 'Cash', 'Cheque', 'Card', 'Razorpay'];

// today in India, as YYYY-MM-DD (the server may run in UTC)
const istToday = (plus = 0) => new Date(Date.now() + 5.5 * 36e5 + plus * 864e5).toISOString().slice(0, 10);

// the payment plan against what has come in: money fills the instalments in order
function planState(inst, paid, today = istToday()) {
  let left = paid;
  return inst.map(i => {
    const covered = Math.min(i.amount, Math.max(0, left)); left -= covered;
    const rest = Math.round((i.amount - covered) * 100) / 100;
    const state = rest <= 0 ? 'paid' : i.due_date && i.due_date < today ? 'overdue' : i.due_date && i.due_date === today ? 'due' : covered > 0 ? 'part' : 'upcoming';
    return { ...i, covered, left: Math.max(0, rest), state };
  });
}

// Indian-system amount in words, for receipts
const ONES = ['', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten', 'Eleven', 'Twelve', 'Thirteen', 'Fourteen', 'Fifteen', 'Sixteen', 'Seventeen', 'Eighteen', 'Nineteen'];
const TENS = ['', '', 'Twenty', 'Thirty', 'Forty', 'Fifty', 'Sixty', 'Seventy', 'Eighty', 'Ninety'];
const two = n => n < 20 ? ONES[n] : TENS[Math.floor(n / 10)] + (n % 10 ? ' ' + ONES[n % 10] : '');
const three = n => (n >= 100 ? ONES[Math.floor(n / 100)] + ' Hundred' + (n % 100 ? ' ' : '') : '') + (n % 100 ? two(n % 100) : '');
function words(n) {
  n = Math.round(n); if (!n) return 'Zero';
  const cr = Math.floor(n / 1e7), l = Math.floor(n % 1e7 / 1e5), t = Math.floor(n % 1e5 / 1e3), r = n % 1e3;
  return [cr && words(cr) + ' Crore', l && two(l) + ' Lakh', t && two(t) + ' Thousand', r && three(r)].filter(Boolean).join(' ');
}

module.exports = function work(crm, h) {
  const { q, wrap, clean, num, date, id, bad, auth, log, digits, phoneOk, esc } = h;
  const plog = (pid, cid, user, body, kind = 'system') => q('INSERT INTO activities(project_id, client_id, user_id, kind, body) VALUES ($1,$2,$3,$4,$5)', [pid, cid, user || null, kind, body]);
  const rupees = n => '₹' + Math.round(Number(n) || 0).toLocaleString('en-IN');

  // one query for every project with its money and work counts; the caller filters
  const PROJ = `SELECT p.*, p.value::float AS value, p.renewal_amount::float AS renewal_amount, c.name AS client, c.company AS client_company, c.phone AS client_phone, u.name AS owner,
      (SELECT COALESCE(SUM(amount),0)::float FROM payments x WHERE x.project_id=p.id) AS paid,
      (SELECT COALESCE(SUM(amount),0)::float FROM expenses e WHERE e.project_id=p.id) AS spent,
      (SELECT COUNT(*)::int FROM tasks t WHERE t.project_id=p.id) AS tasks_total,
      (SELECT COUNT(*)::int FROM tasks t WHERE t.project_id=p.id AND t.done) AS tasks_done,
      (SELECT MAX(paid_on) FROM payments x WHERE x.project_id=p.id) AS last_paid
    FROM projects p JOIN clients c ON c.id=p.client_id LEFT JOIN users u ON u.id=p.owner_id`;
  const instOf = async ids => {
    if (!ids.length) return {};
    const { rows } = await q(`SELECT id, project_id, label, amount::float AS amount, due_date, sort FROM installments WHERE project_id = ANY($1::int[]) ORDER BY project_id, sort, id`, [ids]);
    return rows.reduce((m, r) => ((m[r.project_id] ||= []).push(r), m), {});
  };
  // what is owed on a project right now: overdue instalments, or the whole balance once the deadline has passed with no plan
  const withPlan = (p, inst, today) => {
    const plan = planState(inst || [], p.paid, today), balance = Math.max(0, p.value - p.paid);
    const overdue = plan.filter(i => i.state === 'overdue').reduce((a, i) => a + i.left, 0);
    const next = plan.find(i => i.state !== 'paid') || null;
    return { ...p, balance, overdue, next, planned: plan.reduce((a, i) => a + i.amount, 0), progress: p.tasks_total ? Math.round(p.tasks_done / p.tasks_total * 100) : null };
  };

  /* ---------- overview: the whole business on one screen ---------- */
  crm.get('/work/overview', wrap(async (req, res) => {
    const today = istToday();
    const { rows } = await q(`${PROJ} WHERE p.status <> 'cancelled' ORDER BY p.created_at DESC`);
    const inst = await instOf(rows.map(r => r.id));
    const list = rows.map(p => withPlan(p, inst[p.id], today));
    const [money] = (await q(`SELECT
        (SELECT COALESCE(SUM(amount),0)::float FROM payments) AS received,
        (SELECT COALESCE(SUM(amount),0)::float FROM payments WHERE paid_on >= date_trunc('month', CURRENT_DATE)) AS month,
        (SELECT COALESCE(SUM(amount),0)::float FROM payments WHERE paid_on >= date_trunc('month', CURRENT_DATE) - interval '1 month' AND paid_on < date_trunc('month', CURRENT_DATE)) AS last_month,
        (SELECT COALESCE(SUM(amount),0)::float FROM expenses) AS spent,
        (SELECT COALESCE(SUM(amount),0)::float FROM expenses WHERE spent_on >= date_trunc('month', CURRENT_DATE)) AS spent_month`)).rows;
    money.business = list.reduce((a, p) => a + p.value, 0);
    money.balance = list.reduce((a, p) => a + p.balance, 0);
    money.overdue = list.reduce((a, p) => a + p.overdue, 0);
    money.profit = money.received - money.spent;
    const months = (await q(`SELECT to_char(m, 'Mon') AS label,
        (SELECT COALESCE(SUM(amount),0)::float FROM payments WHERE date_trunc('month', paid_on) = m) AS received,
        (SELECT COALESCE(SUM(amount),0)::float FROM expenses WHERE date_trunc('month', spent_on) = m) AS spent
      FROM generate_series(date_trunc('month', CURRENT_DATE) - interval '5 months', date_trunc('month', CURRENT_DATE), interval '1 month') m`)).rows;

    // what needs doing, most urgent first
    const att = [];
    for (const p of list) {
      const who = { project_id: p.id, project: p.title, client: p.client, client_id: p.client_id, phone: p.client_phone };
      inst[p.id] && planState(inst[p.id], p.paid, today).filter(i => i.state === 'overdue' || i.state === 'due').forEach(i => att.push({ kind: 'money', rank: i.state === 'overdue' ? 0 : 1, date: i.due_date, amount: i.left, label: i.label, ...who }));
      if (!inst[p.id] && p.balance > 0 && p.status === 'live') att.push({ kind: 'money', rank: 1, date: null, amount: p.balance, label: 'Balance after going live', ...who });
      if (ACTIVE.includes(p.status) && p.due_date && p.due_date < today) att.push({ kind: 'late', rank: 2, date: p.due_date, progress: p.progress, ...who });
      else if (ACTIVE.includes(p.status) && p.due_date && p.due_date <= istToday(7)) att.push({ kind: 'deadline', rank: 3, date: p.due_date, progress: p.progress, ...who });
      if (p.renewal_date && p.renewal_date <= istToday(30)) att.push({ kind: 'renewal', rank: 4, date: p.renewal_date, amount: p.renewal_amount, domain: p.domain, ...who });
      if (ACTIVE.includes(p.status) && p.tasks_total && p.tasks_done === p.tasks_total) att.push({ kind: 'done', rank: 5, ...who });
    }
    const tasks = (await q(`SELECT t.id, t.title, t.due_date, p.id AS project_id, p.title AS project, c.name AS client FROM tasks t JOIN projects p ON p.id=t.project_id JOIN clients c ON c.id=p.client_id
      WHERE NOT t.done AND t.due_date IS NOT NULL AND t.due_date <= $1 AND p.status IN ('planning','in_progress','review') ORDER BY t.due_date LIMIT 20`, [istToday(2)])).rows;
    tasks.forEach(t => att.push({ kind: 'task', rank: t.due_date < today ? 2 : 3, date: t.due_date, task_id: t.id, label: t.title, project_id: t.project_id, project: t.project, client: t.client }));
    att.sort((a, b) => a.rank - b.rank || String(a.date || '9').localeCompare(String(b.date || '9')));
    const follow = (await q(`SELECT COUNT(*)::int AS n FROM leads WHERE stage NOT IN ('won','lost') AND next_followup <= CURRENT_DATE`)).rows[0].n;
    const recent = (await q(`SELECT x.id, x.amount::float AS amount, x.paid_on, x.method, p.title AS project, p.id AS project_id, c.name AS client FROM payments x JOIN projects p ON p.id=x.project_id JOIN clients c ON c.id=p.client_id ORDER BY x.paid_on DESC, x.id DESC LIMIT 6`)).rows;
    res.json({ today, money, months, attention: att.slice(0, 30), follow, recent,
      active: list.filter(p => ACTIVE.includes(p.status) || p.status === 'on_hold'),
      dues: list.filter(p => p.balance > 0).sort((a, b) => b.overdue - a.overdue || b.balance - a.balance).slice(0, 8) });
  }));

  /* ---------- project list ---------- */
  crm.get('/projects', wrap(async (req, res) => {
    const st = PROJECT_STATUS.includes(req.query.status) ? req.query.status : null, s = clean(req.query.q, 80), w = [], a = [];
    if (st) { a.push(st); w.push(`p.status=$${a.length}`); }
    else if (req.query.active === '1') w.push(`p.status IN ('planning','in_progress','review','on_hold')`);
    else if (req.query.due === '1') w.push(`p.status <> 'cancelled'`);
    if (s) { a.push(`%${s}%`); w.push(`(p.title ILIKE $${a.length} OR c.name ILIKE $${a.length} OR c.company ILIKE $${a.length} OR p.domain ILIKE $${a.length})`); }
    const { rows } = await q(`${PROJ} ${w.length ? 'WHERE ' + w.join(' AND ') : ''}
      ORDER BY CASE WHEN p.status IN ('planning','in_progress','review') THEN 0 WHEN p.status='on_hold' THEN 1 ELSE 2 END, p.due_date NULLS LAST, p.created_at DESC LIMIT 1000`, a);
    const inst = await instOf(rows.map(r => r.id)), today = istToday();
    let list = rows.map(p => withPlan(p, inst[p.id], today));
    if (req.query.due === '1') list = list.filter(p => p.balance > 0);
    res.json(list);
  }));

  /* ---------- one project, everything about it ---------- */
  crm.get('/projects/:id', wrap(async (req, res) => {
    const pid = id(req.params.id);
    const { rows } = await q(`${PROJ} WHERE p.id=$1`, [pid]); if (!rows[0]) return bad(res, 'Project not found.', 404);
    const [tasks, inst, pays, exps, acts] = await Promise.all([
      q('SELECT id, title, done, done_at, due_date, sort FROM tasks WHERE project_id=$1 ORDER BY sort, id', [pid]),
      q('SELECT id, label, amount::float AS amount, due_date, sort FROM installments WHERE project_id=$1 ORDER BY sort, id', [pid]),
      q('SELECT x.*, x.amount::float AS amount, u.name AS by_name FROM payments x LEFT JOIN users u ON u.id=x.created_by WHERE x.project_id=$1 ORDER BY x.paid_on DESC, x.id DESC', [pid]),
      q('SELECT e.*, e.amount::float AS amount FROM expenses e WHERE e.project_id=$1 ORDER BY e.spent_on DESC, e.id DESC', [pid]),
      q('SELECT a.*, u.name AS user_name FROM activities a LEFT JOIN users u ON u.id=a.user_id WHERE a.project_id=$1 ORDER BY a.created_at DESC LIMIT 100', [pid]),
    ]);
    const p = withPlan(rows[0], inst.rows, istToday());
    const c = (await q('SELECT id, name, company, phone, email, gstin, address FROM clients WHERE id=$1', [p.client_id])).rows[0];
    res.json({ ...p, client: c, tasks: tasks.rows, plan: planState(inst.rows, p.paid), payments: pays.rows, expenses: exps.rows, activities: acts.rows });
  }));

  /* ---------- create: client (new or existing) + project + work list + plan + advance, in one go ---------- */
  function projectInput(b) {
    const p = { title: clean(b.title, 150), service: clean(b.service, 120), value: num(b.value) ?? 0, status: PROJECT_STATUS.includes(b.status) ? b.status : 'planning',
      start_date: date(b.start_date), due_date: date(b.due_date), domain: clean(b.domain, 150), renewal_date: date(b.renewal_date), renewal_amount: num(b.renewal_amount),
      link: clean(b.link, 300), owner_id: id(b.owner_id) || null, notes: clean(b.notes, 4000) };
    if (!p.title) return { err: 'Enter a project title.' };
    return { p };
  }
  const lines = s => String(s || '').split(/\r?\n/).map(x => x.replace(/^\s*[-*•\d.)]+\s*/, '').trim().slice(0, 200)).filter(Boolean).slice(0, 100);
  const cleanPlan = plan => (Array.isArray(plan) ? plan : []).map(i => ({ label: clean(i.label, 80), amount: num(i.amount), due_date: date(i.due_date) })).filter(i => i.label && i.amount).slice(0, 24);
  async function insertProject(cid, p, user) {
    const r = await q(`INSERT INTO projects(client_id,title,service,value,status,start_date,due_date,domain,renewal_date,renewal_amount,link,owner_id,notes) VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12,$13) RETURNING id`,
      [cid, p.title, p.service, p.value, p.status, p.start_date, p.due_date, p.domain, p.renewal_date, p.renewal_amount, p.link || null, p.owner_id || user, p.notes]);
    return r.rows[0].id;
  }
  crm.post('/projects', wrap(async (req, res) => {
    const b = req.body || {};
    const { p, err } = projectInput(b); if (err) return bad(res, err);
    let cid = id(b.client_id);
    if (cid) { if (!(await q('SELECT 1 FROM clients WHERE id=$1', [cid])).rows[0]) return bad(res, 'Client not found.'); }
    else {
      const name = clean(b.client_name, 100), phone = digits(clean(b.client_phone, 20));
      if (!name) return bad(res, 'Pick a client, or type the new client\'s name.');
      if (phone && !phoneOk(phone)) return bad(res, 'Client mobile must be a valid 10-digit number.');
      cid = (await q('INSERT INTO clients(name, company, phone) VALUES ($1,$2,$3) RETURNING id', [name, clean(b.client_company, 150), phone || null])).rows[0].id;
      await log({ client: cid, user: req.user.id, body: `Client added by ${req.user.name}.` });
    }
    const plan = cleanPlan(b.plan), adv = num(b.advance);
    if (adv && adv > p.value && p.value) return bad(res, 'The advance is more than the project value.');
    if (!p.start_date) p.start_date = istToday();
    if (adv && p.status === 'planning') p.status = 'in_progress';
    const pid = await insertProject(cid, p, req.user.id);
    for (const [i, t] of lines(b.tasks).entries()) await q('INSERT INTO tasks(project_id, title, sort) VALUES ($1,$2,$3)', [pid, t, i]);
    for (const [i, x] of plan.entries()) await q('INSERT INTO installments(project_id, label, amount, due_date, sort) VALUES ($1,$2,$3,$4,$5)', [pid, x.label, x.amount, x.due_date, i]);
    if (adv) await q(`INSERT INTO payments(project_id, amount, paid_on, method, note, created_by) VALUES ($1,$2,COALESCE($3::date, CURRENT_DATE),$4,'Advance',$5)`, [pid, adv, date(b.paid_on), METHODS.includes(b.method) ? b.method : null, req.user.id]);
    await plog(pid, cid, req.user.id, `Project "${p.title}" started at ${rupees(p.value)}${adv ? `, advance ${rupees(adv)} received` : ''}.`);
    res.json({ ok: true, id: pid, client_id: cid });
  }));
  // kept for the client page's "Add project"
  crm.post('/clients/:id/projects', wrap(async (req, res) => {
    const { p, err } = projectInput(req.body || {}); if (err) return bad(res, err);
    const cid = id(req.params.id); if (!(await q('SELECT 1 FROM clients WHERE id=$1', [cid])).rows[0]) return bad(res, 'Client not found.', 404);
    const pid = await insertProject(cid, p, req.user.id);
    await plog(pid, cid, req.user.id, `Project "${p.title}" added.`);
    res.json({ ok: true, id: pid });
  }));
  crm.put('/projects/:id', wrap(async (req, res) => {
    const { p, err } = projectInput(req.body || {}); if (err) return bad(res, err);
    const pid = id(req.params.id);
    const old = (await q('SELECT client_id, status, value::float AS value FROM projects WHERE id=$1', [pid])).rows[0]; if (!old) return bad(res, 'Project not found.', 404);
    await q(`UPDATE projects SET title=$1,service=$2,value=$3,status=$4,start_date=$5,due_date=$6,domain=$7,renewal_date=$8,renewal_amount=$9,link=$10,owner_id=$11,notes=$12 WHERE id=$13`,
      [p.title, p.service, p.value, p.status, p.start_date, p.due_date, p.domain, p.renewal_date, p.renewal_amount, p.link || null, p.owner_id, p.notes, pid]);
    if (old.status !== p.status) await plog(pid, old.client_id, req.user.id, `Status: ${old.status.replace('_', ' ')} → ${p.status.replace('_', ' ')}.`);
    if (old.value !== p.value) await plog(pid, old.client_id, req.user.id, `Project value changed from ${rupees(old.value)} to ${rupees(p.value)}.`);
    res.json({ ok: true });
  }));
  crm.patch('/projects/:id/status', wrap(async (req, res) => {
    const pid = id(req.params.id), st = req.body?.status; if (!PROJECT_STATUS.includes(st)) return bad(res, 'Unknown status.');
    const old = (await q('SELECT client_id, status FROM projects WHERE id=$1', [pid])).rows[0]; if (!old) return bad(res, 'Project not found.', 404);
    if (old.status === st) return res.json({ ok: true });
    await q('UPDATE projects SET status=$1 WHERE id=$2', [st, pid]);
    await plog(pid, old.client_id, req.user.id, `Status: ${old.status.replace('_', ' ')} → ${st.replace('_', ' ')}.`);
    res.json({ ok: true });
  }));
  crm.delete('/projects/:id', auth('admin'), wrap(async (req, res) => { await q('DELETE FROM projects WHERE id=$1', [id(req.params.id)]); res.json({ ok: true }); }));
  crm.post('/projects/:id/notes', wrap(async (req, res) => {
    const pid = id(req.params.id), body = clean(req.body?.body, 3000); if (!body) return bad(res, 'Write something first.');
    const pr = (await q('SELECT client_id FROM projects WHERE id=$1', [pid])).rows[0]; if (!pr) return bad(res, 'Project not found.', 404);
    await plog(pid, pr.client_id, req.user.id, body, ['call', 'whatsapp', 'meeting', 'email'].includes(req.body?.kind) ? req.body.kind : 'note');
    res.json({ ok: true });
  }));

  /* ---------- work checklist ---------- */
  const projOf = async pid => (await q('SELECT id, client_id, title, status FROM projects WHERE id=$1', [pid])).rows[0];
  crm.post('/projects/:id/tasks', wrap(async (req, res) => {
    const p = await projOf(id(req.params.id)); if (!p) return bad(res, 'Project not found.', 404);
    const add = lines(req.body?.titles); if (!add.length) return bad(res, 'Write the work to add, one per line.');
    const start = (await q('SELECT COALESCE(MAX(sort),-1)+1 AS s FROM tasks WHERE project_id=$1', [p.id])).rows[0].s;
    for (const [i, t] of add.entries()) await q('INSERT INTO tasks(project_id, title, due_date, sort) VALUES ($1,$2,$3,$4)', [p.id, t, date(req.body?.due_date), start + i]);
    res.json({ ok: true, added: add.length });
  }));
  crm.patch('/tasks/:id', wrap(async (req, res) => {
    const tid = id(req.params.id), b = req.body || {};
    const t = (await q('SELECT t.*, p.client_id, p.status, p.title AS project FROM tasks t JOIN projects p ON p.id=t.project_id WHERE t.id=$1', [tid])).rows[0]; if (!t) return bad(res, 'Work item not found.', 404);
    if (b.title !== undefined) { const v = clean(b.title, 200); if (!v) return bad(res, 'The work item needs a name.'); await q('UPDATE tasks SET title=$1 WHERE id=$2', [v, tid]); }
    if (b.due_date !== undefined) await q('UPDATE tasks SET due_date=$1 WHERE id=$2', [date(b.due_date), tid]);
    let moved = null;
    if (b.done !== undefined && !!b.done !== t.done) {
      await q('UPDATE tasks SET done=$1, done_at=$2 WHERE id=$3', [!!b.done, b.done ? new Date() : null, tid]);
      if (b.done) await plog(t.project_id, t.client_id, req.user.id, `Done: ${t.title}`);
      // the first finished item means work has started
      if (b.done && t.status === 'planning') { await q(`UPDATE projects SET status='in_progress' WHERE id=$1`, [t.project_id]); moved = 'in_progress'; }
    }
    res.json({ ok: true, moved });
  }));
  crm.delete('/tasks/:id', wrap(async (req, res) => { await q('DELETE FROM tasks WHERE id=$1', [id(req.params.id)]); res.json({ ok: true }); }));

  /* ---------- payment plan ---------- */
  crm.put('/projects/:id/plan', wrap(async (req, res) => {
    const p = await projOf(id(req.params.id)); if (!p) return bad(res, 'Project not found.', 404);
    const plan = cleanPlan(req.body?.plan);
    await q('DELETE FROM installments WHERE project_id=$1', [p.id]);
    for (const [i, x] of plan.entries()) await q('INSERT INTO installments(project_id, label, amount, due_date, sort) VALUES ($1,$2,$3,$4,$5)', [p.id, x.label, x.amount, x.due_date, i]);
    await plog(p.id, p.client_id, req.user.id, plan.length ? `Payment plan set: ${plan.map(x => `${x.label} ${rupees(x.amount)}`).join(', ')}.` : 'Payment plan removed.');
    res.json({ ok: true });
  }));

  /* ---------- payments ---------- */
  crm.post('/projects/:id/payments', wrap(async (req, res) => {
    const p = await projOf(id(req.params.id)); if (!p) return bad(res, 'Project not found.', 404);
    const amount = num(req.body?.amount); if (!amount) return bad(res, 'Enter the amount received.');
    const r = await q(`INSERT INTO payments(project_id, amount, paid_on, method, note, created_by) VALUES ($1,$2,COALESCE($3::date, CURRENT_DATE),$4,$5,$6) RETURNING id`,
      [p.id, amount, date(req.body?.paid_on), clean(req.body?.method, 40) || null, clean(req.body?.note, 300) || null, req.user.id]);
    await plog(p.id, p.client_id, req.user.id, `Payment received: ${rupees(amount)}${req.body?.method ? ' by ' + clean(req.body.method, 40) : ''}.`);
    res.json({ ok: true, id: r.rows[0].id });
  }));
  crm.delete('/payments/:id', auth('admin'), wrap(async (req, res) => {
    const x = (await q('SELECT x.amount::float AS amount, p.id AS pid, p.client_id FROM payments x JOIN projects p ON p.id=x.project_id WHERE x.id=$1', [id(req.params.id)])).rows[0];
    await q('DELETE FROM payments WHERE id=$1', [id(req.params.id)]);
    if (x) await plog(x.pid, x.client_id, req.user.id, `Payment of ${rupees(x.amount)} deleted.`);
    res.json({ ok: true });
  }));
  crm.get('/payments', wrap(async (req, res) => {
    const { rows } = await q(`SELECT x.*, x.amount::float AS amount, p.title AS project, p.id AS project_id, c.name AS client, c.id AS client_id, u.name AS by_name FROM payments x JOIN projects p ON p.id=x.project_id JOIN clients c ON c.id=p.client_id LEFT JOIN users u ON u.id=x.created_by ORDER BY x.paid_on DESC, x.id DESC LIMIT 2000`);
    res.json(rows);
  }));

  /* ---------- expenses (what a job cost us) ---------- */
  crm.post('/projects/:id/expenses', wrap(async (req, res) => {
    const p = await projOf(id(req.params.id)); if (!p) return bad(res, 'Project not found.', 404);
    const amount = num(req.body?.amount), what = clean(req.body?.what, 200);
    if (!amount) return bad(res, 'Enter the amount spent.'); if (!what) return bad(res, 'Write what it was for, e.g. Domain, Hosting, Freelancer.');
    await q(`INSERT INTO expenses(project_id, amount, spent_on, what, created_by) VALUES ($1,$2,COALESCE($3::date, CURRENT_DATE),$4,$5)`, [p.id, amount, date(req.body?.spent_on), what, req.user.id]);
    await plog(p.id, p.client_id, req.user.id, `Spent ${rupees(amount)} on ${what}.`);
    res.json({ ok: true });
  }));
  crm.delete('/expenses/:id', wrap(async (req, res) => { await q('DELETE FROM expenses WHERE id=$1', [id(req.params.id)]); res.json({ ok: true }); }));

  /* ---------- receipt for a payment (print or save as PDF from the browser) ---------- */
  crm.get('/payments/:id/receipt', wrap(async (req, res) => {
    const x = (await q(`SELECT x.*, x.amount::float AS amount, p.id AS pid, p.title, p.value::float AS value, c.name, c.company, c.phone, c.gstin, c.address,
        (SELECT COALESCE(SUM(amount),0)::float FROM payments y WHERE y.project_id=p.id AND (y.paid_on < x.paid_on OR (y.paid_on = x.paid_on AND y.id <= x.id))) AS to_date
      FROM payments x JOIN projects p ON p.id=x.project_id JOIN clients c ON c.id=p.client_id WHERE x.id=$1`, [id(req.params.id)])).rows[0];
    if (!x) return res.status(404).type('text').send('Receipt not found');
    const no = `WWI/${x.paid_on.slice(0, 4)}/${String(x.id).padStart(4, '0')}`, d = new Date(x.paid_on + 'T00:00:00').toLocaleDateString('en-IN', { day: 'numeric', month: 'long', year: 'numeric' });
    const bal = Math.max(0, x.value - x.to_date);
    res.set('Cache-Control', 'no-store').type('html').send(`<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Receipt ${esc(no)} · ${esc(x.name)}</title>
<style>*{box-sizing:border-box}body{font:15px/1.5 "Segoe UI",system-ui,sans-serif;color:#151922;background:#F3F4F6;margin:0;padding:28px 14px}.r{max-width:720px;margin:0 auto;background:#fff;border:1px solid #E3E6EB;border-radius:12px;padding:36px 40px}
.h{display:flex;justify-content:space-between;gap:20px;border-bottom:2px solid #F38028;padding-bottom:18px;margin-bottom:22px}.h b{font-size:1.35rem;display:block}.h small,.m small{color:#7A8292;display:block}
h1{font-size:1.05rem;letter-spacing:.08em;text-transform:uppercase;color:#C9600E;margin:0 0 4px;text-align:right}.m{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:22px}
table{width:100%;border-collapse:collapse}td{padding:10px 0;border-bottom:1px solid #EEF0F3}td:last-child{text-align:right;font-variant-numeric:tabular-nums}tr.t td{font-weight:700;font-size:1.15rem;border-bottom:2px solid #151922}
.w{background:#FFF1E6;border-radius:8px;padding:10px 14px;margin:18px 0}.f{margin-top:34px;color:#7A8292;font-size:.84rem;display:flex;justify-content:space-between;gap:20px;align-items:flex-end}.s{text-align:right;color:#151922}
.p{text-align:center;margin:18px 0 0}.p button{font:600 .95rem system-ui;background:#F38028;color:#fff;border:0;border-radius:8px;padding:10px 18px;cursor:pointer}@media print{body{background:#fff;padding:0}.r{border:0;padding:10px}.p{display:none}}</style></head>
<body><div class="r"><div class="h"><div><b>Web Works India</b><small>Verma Complex, 1st Floor, Near A-Mart Chauraha, Sitapur Road, Lucknow 226021</small><small>WhatsApp +91 78006 04082 · www.webworksindia.in</small></div><div><h1>Payment receipt</h1><small style="text-align:right">No. ${esc(no)}<br>${esc(d)}</small></div></div>
<div class="m"><div><small>Received from</small><b>${esc(x.company || x.name)}</b>${x.company && x.company !== x.name ? `<div>${esc(x.name)}</div>` : ''}${x.phone ? `<div>+91 ${esc(x.phone)}</div>` : ''}${x.gstin ? `<div>GSTIN ${esc(x.gstin)}</div>` : ''}${x.address ? `<div>${esc(x.address)}</div>` : ''}</div>
<div><small>For</small><b>${esc(x.title)}</b>${x.note ? `<div>${esc(x.note)}</div>` : ''}<div>Paid by ${esc(x.method || '—')}</div></div></div>
<table><tr class="t"><td>Amount received</td><td>${rupees(x.amount)}</td></tr><tr><td>Project value</td><td>${rupees(x.value)}</td></tr><tr><td>Received so far (with this payment)</td><td>${rupees(x.to_date)}</td></tr><tr><td>Balance</td><td>${bal ? rupees(bal) : 'Nil, fully paid'}</td></tr></table>
<div class="w">Rupees ${esc(words(x.amount))} only</div>
<div class="f"><div>This is a payment receipt, not a tax invoice.<br>Thank you for your business.</div><div class="s">For Web Works India<br><br><br><small>Authorised signatory</small></div></div></div>
<div class="p"><button onclick="print()">Print or save as PDF</button></div></body></html>`);
  }));
};
module.exports.planState = planState;
module.exports.words = words;
