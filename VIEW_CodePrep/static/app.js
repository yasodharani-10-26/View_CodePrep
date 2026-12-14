/* VIEW CodePrep - single page app (no external libraries) */
(() => {
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const app = $('#app');
let ME = null, CFG = null, timers = [], cleanup = [];
const LV = ['Easy', 'Medium', 'Hard'];
const VNAME = { AC: 'Accepted', WA: 'Wrong answer', TLE: 'Time limit exceeded', RE: 'Runtime error', CE: 'Compilation error', OLE: 'Output limit exceeded', OK: 'Ran', SUBMITTED: 'Submitted' };
const store = { get(k) { try { return localStorage.getItem(k); } catch { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch {} } };

async function api(method, path, body) {
  const r = await fetch(path, { method, headers: { 'Content-Type': 'application/json' }, body: body !== undefined ? JSON.stringify(body) : undefined, credentials: 'same-origin' });
  let d = {}; try { d = await r.json(); } catch {}
  if (r.status === 401 && !path.includes('/login') && path !== '/api/me') { ME = null; location.hash = 'login'; throw new Error(d.error || 'Please log in'); }
  if (!r.ok) throw new Error(d.error || ('Request failed (' + r.status + ')'));
  return d;
}
function toast(msg, bad) { const t = $('#toast'); t.textContent = msg; t.className = bad ? 'bad' : ''; t.hidden = false; clearTimeout(toast.h); toast.h = setTimeout(() => t.hidden = true, bad ? 5000 : 2800); }
function dialog(html, onOpen) { $('#dlg-body').innerHTML = html; $('#dlg').hidden = false; onOpen && onOpen($('#dlg-body')); }
function closeDialog() { $('#dlg').hidden = true; }
$('#dlg').addEventListener('click', (e) => { if (e.target.id === 'dlg' || e.target.closest('[data-close]')) closeDialog(); });
const fmt = (t) => t ? new Date(t * 1000).toLocaleString([], { day: '2-digit', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' }) : '—';
const ago = (t) => { if (!t) return 'never'; const s = Date.now() / 1000 - t; if (s < 90) return 'just now'; if (s < 3600) return Math.round(s / 60) + ' min ago'; if (s < 86400) return Math.round(s / 3600) + ' h ago'; return Math.round(s / 86400) + ' days ago'; };
const pill = (lv) => `<span class="pill ${esc(lv)}">${esc(lv)}</span>`;
const stpill = (s) => `<span class="pill st-${s}">${s === 'live' ? 'LIVE' : s === 'upcoming' ? 'Upcoming' : 'Ended'}</span>`;
const bar = (v, max, col) => `<div class="bar"><i style="width:${max ? Math.min(100, 100 * v / max) : 0}%${col ? ';background:' + col : ''}"></i></div>`;
const langName = (id) => (CFG.languages.find((l) => l.id === id) || {}).name || id;
function clearTimers() { timers.forEach(clearInterval); timers = []; cleanup.forEach((f) => f()); cleanup = []; document.body.classList.remove('exam'); }
const dl = (path) => { const a = document.createElement('a'); a.href = path; a.download = ''; document.body.append(a); a.click(); a.remove(); };
function toLocalInput(ts) { const d = new Date(ts * 1000); const p = (n) => String(n).padStart(2, '0'); return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}T${p(d.getHours())}:${p(d.getMinutes())}`; }

/* ======================================================= code editor */
function Editor(host, { blockCopy, onBlocked, onBulk, onChange } = {}) {
  host.innerHTML = '<div class="gut"></div><textarea spellcheck="false" autocapitalize="off" autocomplete="off" aria-label="Code editor"></textarea>';
  const ta = $('textarea', host), gut = $('.gut', host);
  let prev = '';
  const lines = () => { const n = ta.value.split('\n').length; if (gut.childElementCount !== n) gut.innerHTML = Array.from({ length: n }, (_, i) => `<div>${i + 1}</div>`).join(''); gut.scrollTop = ta.scrollTop; };
  ta.addEventListener('scroll', () => gut.scrollTop = ta.scrollTop);
  const block = (e, what) => { if (!blockCopy) return; e.preventDefault(); e.stopPropagation(); onBlocked && onBlocked(what); };
  ['copy', 'cut', 'paste', 'drop'].forEach((ev) => ta.addEventListener(ev, (e) => block(e, ev)));
  ta.addEventListener('dragstart', (e) => blockCopy && e.preventDefault());
  ta.addEventListener('contextmenu', (e) => blockCopy && e.preventDefault());
  ta.addEventListener('beforeinput', (e) => { if (blockCopy && /insertFromPaste|insertFromDrop|insertFromYank|insertReplacementText/.test(e.inputType)) block(e, 'paste'); });
  const pairs = { '(': ')', '[': ']', '{': '}', '"': '"', "'": "'" };
  ta.addEventListener('keydown', (e) => {
    const k = e.key.toLowerCase(), mod = e.ctrlKey || e.metaKey;
    if (blockCopy && mod && ['c', 'v', 'x'].includes(k)) return block(e, k === 'v' ? 'paste' : 'copy');
    if (blockCopy && e.shiftKey && k === 'insert') return block(e, 'paste');
    const s = ta.selectionStart, en = ta.selectionEnd, v = ta.value;
    if (e.key === 'Tab') {
      e.preventDefault();
      if (s !== en && v.slice(s, en).includes('\n')) {
        const ls = v.lastIndexOf('\n', s - 1) + 1; const block_ = v.slice(ls, en);
        const nb = e.shiftKey ? block_.replace(/^ {1,4}/gm, '') : block_.replace(/^/gm, '    ');
        ta.setRangeText(nb, ls, en, 'select');
      } else if (!e.shiftKey) ta.setRangeText('    ', s, en, 'end');
      fire(); return;
    }
    if (e.key === 'Enter' && !mod) {
      e.preventDefault();
      const ls = v.lastIndexOf('\n', s - 1) + 1; const cur = v.slice(ls, s); let ind = cur.match(/^\s*/)[0];
      const before = v[s - 1], after = v[s];
      if (/[{:(\[]\s*$/.test(cur)) ind += '    ';
      if (before === '{' && after === '}') { ta.setRangeText('\n' + ind + '\n' + ind.slice(4), s, en, 'start'); ta.selectionStart = ta.selectionEnd = s + 1 + ind.length; }
      else ta.setRangeText('\n' + ind, s, en, 'end');
      fire(); return;
    }
    if (pairs[e.key] && s === en && !mod) {
      const nx = v[s];
      if ((e.key === '"' || e.key === "'") && nx === e.key) { e.preventDefault(); ta.selectionStart = ta.selectionEnd = s + 1; return; }
      if (!nx || /[\s)\]};,]/.test(nx)) { e.preventDefault(); ta.setRangeText(e.key + pairs[e.key], s, en, 'start'); ta.selectionStart = ta.selectionEnd = s + 1; fire(); return; }
    }
    if ([')', ']', '}'].includes(e.key) && v[s] === e.key && s === en) { e.preventDefault(); ta.selectionStart = ta.selectionEnd = s + 1; return; }
    if (e.key === 'Backspace' && s === en && pairs[v[s - 1]] === v[s] && v[s]) { e.preventDefault(); ta.setRangeText('', s - 1, s + 1, 'end'); fire(); }
  });
  function fire() { lines(); onChange && onChange(ta.value); prev = ta.value; }
  ta.addEventListener('input', (e) => {
    const grew = ta.value.length - prev.length;
    if (blockCopy && grew > 80 && !/insertText|insertLineBreak/.test(e.inputType || '')) onBulk && onBulk(grew);
    fire();
  });
  return { get: () => ta.value, set: (v) => { ta.value = v; prev = v; lines(); }, focus: () => ta.focus(), el: ta };
}

/* ======================================================= layout */
function renderNav() {
  const h = location.hash.slice(1).split('/')[0] || '';
  const items = !ME ? [] : ME.role === 'admin'
    ? [['a-dash', 'Dashboard'], ['a-exams', 'Exams'], ['a-bank', 'Question bank'], ['a-students', 'Students'], ['a-rank', 'Rankings'], ['a-attendance', 'Attendance'], ['practice', 'Try practice'], ['a-settings', 'Settings']]
    : [['home', 'Dashboard'], ['exams', 'Exams'], ['practice', 'Practice'], ['leaderboard', 'Leaderboard'], ['profile', 'Profile']];
  $('#nav').innerHTML = items.map(([k, l]) => `<a href="#${k}" class="${h === k || (k === 'a-exams' && h === 'a-exam') || (k === 'a-exams' && h === 'a-report') || (k === 'a-bank' && (h === 'a-problem' || h === 'a-ai')) || (k === 'a-students' && h === 'a-student') ? 'on' : ''}">${l}</a>`).join('');
  $('#who').innerHTML = ME ? `<span>${esc(ME.name)}${ME.role === 'student' ? ' · ' + esc(ME.roll) + ' · ' + esc(ME.branch || '') : ' · Trainer'}</span><button id="logout">Log out</button>` : '';
  if (ME) $('#logout').onclick = async () => { await api('POST', '/api/logout').catch(() => {}); ME = null; location.hash = 'login'; };
}

/* ======================================================= auth */
function viewLogin(reg) {
  const br = ['CSE', 'CSM', 'CAI', 'CSD', 'CSC', 'IT', 'ECE', 'EEE', 'MECH', 'CIVIL'];
  app.innerHTML = `<div class="auth">
   <div class="hero"><div class="crest" style="width:64px;height:64px;font-size:34px">V</div><h1>CodePrep</h1><p style="color:#dbe4f3">Coding practice and proctored assessments for interview preparation — ${esc(CFG.college)}.</p>
    <ul><li>Practise interview problems in C, C++, Java and Python</li><li>Your code is checked against hidden test cases, like real placement tests</li><li>Register for scheduled coding exams and see your scores</li><li>Earn credit points and climb the leaderboard</li></ul>
    <p class="small" style="color:#dbe4f3;margin-top:18px;border-top:1px solid rgba(255,255,255,.2);padding-top:12px">Platform maintained by <b style="color:#fff">${esc(CFG.maintainer_name)}</b><br>${esc(CFG.maintainer_designation)} · 📞 ${esc(CFG.maintainer_phone)}</p></div>
   ${reg ? `<form id="f"><h2>Student registration</h2>
     <div class="grid g3" style="gap:10px"><label class="f">Full name<input name="name" required autocomplete="name"></label><label class="f">Roll number<input name="roll" required placeholder="e.g. 22NM1A0501"></label>
     <label class="f">Branch<select name="branch" required><option value="">Select</option>${br.map((b) => `<option>${b}</option>`).join('')}</select></label>
     <label class="f">Section<input name="section" placeholder="A"></label><label class="f">Year<select name="year"><option>IV</option><option>III</option><option>II</option><option>I</option></select></label>
     <label class="f">Phone<input name="phone" inputmode="tel"></label></div>
     <label class="f">Email<input name="email" type="email"></label><label class="f">Password (min 6 characters)<input name="password" type="password" required minlength="6"></label>
     <p id="msg" class="bad small"></p><button class="pri">Register</button><p class="small muted">Already registered? <a href="#login">Log in</a></p></form>`
   : `<form id="f"><h2>Log in</h2><label class="f">Roll number (trainers: username)<input name="roll" required autocomplete="username"></label>
     <label class="f">Password<input name="password" type="password" required autocomplete="current-password"></label>
     <p id="msg" class="bad small"></p><button class="pri">Log in</button>${CFG.registration_open ? '<p class="small muted">New student? <a href="#register">Register here</a></p>' : ''}
     <p class="small muted">Only one active login is allowed per student. Logging in on another device ends the earlier session.</p>${CFG.home_link && !location.host.includes('trycloudflare') && location.host !== new URL(CFG.home_link).host ? `<p class="small">🏠 From home, use <a href="${esc(CFG.home_link)}">${esc(CFG.home_link)}</a></p>` : ''}</form>`}</div>`;
  $('#f').onsubmit = async (e) => {
    e.preventDefault(); const d = Object.fromEntries(new FormData(e.target));
    try {
      if (reg) { const r = await api('POST', '/api/register', d); if (r.status === 'pending') { $('#msg').className = 'ok small'; $('#msg').textContent = 'Registered. Your account will be activated by the Training & Placement cell.'; return; } toast('Registration successful. Please log in.'); location.hash = 'login'; return; }
      const r = await api('POST', '/api/login', d); ME = r.user; location.hash = ME.role === 'admin' ? 'a-dash' : 'home';
    } catch (err) { $('#msg').textContent = err.message; }
  };
}

/* ======================================================= student dashboard */
async function viewHome() {
  const [d, ex] = await Promise.all([api('GET', '/api/my/dashboard'), api('GET', '/api/exams')]);
  const act = new Set(d.active_days); const days = [...Array(30)].map((_, i) => { const t = new Date(Date.now() - (29 - i) * 864e5); return t.toLocaleDateString('en-CA'); });
  const open = ex.exams.filter((e) => e.status !== 'ended' && e.eligible);
  app.innerHTML = `<div class="head"><div><h2>Welcome, ${esc(ME.name)}</h2><p class="muted">${esc(ME.roll)} · ${esc(ME.branch)} ${esc(ME.section || '')}</p></div><a href="#practice"><button class="pri">Start practising</button></a></div>
  ${d.standing ? `<div class="card standing"><div><span class="small muted">Your rank</span><b>#${d.standing.rank}</b><span class="small muted">of ${d.students_ranked} students</span></div>
    <div><span class="small muted">Credit points</span><b>${d.standing.credits}</b><span class="small muted">practice ${d.standing.practice_credits} · exams ${d.standing.exam_credits}</span></div>
    <div><span class="small muted">Readiness</span><b class="rd">${esc(d.standing.readiness)}</b><span class="small muted">service ${d.standing.tier1} · specialist ${d.standing.tier2} · product ${d.standing.tier3} solved</span></div>
    <div><span class="small muted">Streak</span><b>${d.standing.streak}🔥</b><span class="small muted">${d.standing.median_solve_min != null ? 'typical solve time ' + d.standing.median_solve_min + ' min' : 'days in a row'}</span></div>
    <a href="#leaderboard"><button class="nv">View leaderboard</button></a></div>` : ''}
  <div class="tiles"><div class="tile r"><span>Practice problems solved</span><b>${d.solved}</b><span>of ${d.total_problems}</span></div><div class="tile"><span>Practice points</span><b>${d.points}</b><span>${d.submissions} submissions</span></div>
   <div class="tile g"><span>Exams attended</span><b>${d.exams.filter((e) => e.attended).length}</b><span>of ${d.exams.length} registered</span></div><div class="tile o"><span>Active days (last 30)</span><b>${d.active_days.length}</b><span>keep a daily streak</span></div></div>
  <div class="grid g2">
   <div class="card"><h3>Exams for you</h3>${open.length ? open.map(examCard).join('') : '<p class="muted">No upcoming exams right now. Keep practising.</p>'}</div>
   <div class="card"><h3>Your exam scores</h3>${d.exams.length ? `<div class="scroll"><table><tr><th>Exam</th><th>Date</th><th>Attended</th><th>Score</th></tr>${d.exams.map((e) => `<tr><td>${esc(e.title)}</td><td>${fmt(e.start_ts)}</td><td>${e.finish_reason === 'malpractice' || e.finish_reason === 'violations' ? '<span class="bad">Terminated (malpractice)</span>' : e.attended ? '<span class="ok">Present</span>' : e.status === 'ended' ? '<span class="bad">Absent</span>' : '—'}</td><td>${e.score == null ? '<span class="muted">after exam</span>' : `<b>${e.score}</b> / ${e.total}`}</td></tr>`).join('')}</table></div>` : '<p class="muted">You have not registered for any exam yet.</p>'}</div>
   <div class="card"><h3>Solved by level</h3>${LV.map((l) => `<div class="hrow"><span class="${l}">${l}</span>${bar(d.by_level[l][0], d.by_level[l][1])}<span>${d.by_level[l][0]}/${d.by_level[l][1]}</span></div>`).join('')}
    <h3 style="margin-top:16px">Topic coverage</h3>${Object.entries(d.topics).sort().map(([t, [a, b]]) => `<div class="hrow"><span>${esc(t)}</span>${bar(a, b)}<span>${a}/${b}</span></div>`).join('')}</div>
   <div class="card"><h3>Practice activity · last 30 days</h3><div class="strip">${days.map((x) => `<i class="${act.has(x) ? 'on' : ''}" title="${x}"></i>`).join('')}</div>
    <h3 style="margin-top:16px">Recent submissions</h3>${d.recent.length ? `<table>${d.recent.map((s) => `<tr><td><a href="#practice/${s.problem_id}">${esc(s.title)}</a></td><td class="v-${s.verdict}">${VNAME[s.verdict] || s.verdict}</td><td>${s.passed}/${s.total}</td><td class="small muted">${esc(langName(s.lang))} · ${ago(s.created)}</td></tr>`).join('')}</table>` : '<p class="muted">No submissions yet.</p>'}</div>
  </div>`;
  bindExamButtons();
  timers.push(setInterval(() => { if (location.hash === '#home') route(); }, 60000));
}
function examCard(e) {
  let act = '';
  if (!e.eligible) act = '<span class="muted small">Not open to your branch</span>';
  else if (e.finished && (e.finish_reason === 'malpractice' || e.finish_reason === 'violations')) act = `<a href="#result/${e.id}"><span class="pill bad">Terminated: malpractice</span></a>`;
  else if (e.finished) act = `<a href="#result/${e.id}"><button class="sm">View result</button></a>`;
  else if (e.can_start) act = `<a href="#exam/${e.id}"><button class="pri">${e.started ? 'Resume exam' : 'Enter exam'}</button></a>`;
  else if (e.can_register) act = `<button class="nv" data-reg="${e.id}">Register</button>`;
  else if (e.registered) act = e.status === 'upcoming' ? '<span class="ok small">Registered ✓ — come back at the start time</span>' : e.late_closed ? '<span class="bad small">Entry closed</span>' : '';
  else act = `<span class="muted small">${e.status === 'ended' ? 'Missed' : 'Registration closed'}</span>`;
  return `<div style="border:1px solid var(--line);border-radius:9px;padding:10px 12px;margin:8px 0"><div class="row"><b>${esc(e.title)}</b>${stpill(e.status)}<span class="sp"></span>${act}</div>
   <div class="small muted" style="margin-top:4px">${e.rules.mode === 'remote' || e.rules.webcam ? '<b style="color:var(--navy2)">Home / remote · webcam required</b> · ' : ''}${fmt(e.start_ts)} · ${e.duration_min} min · ${e.questions} question(s) · ${e.total_marks} marks${e.require_reg && e.reg_deadline ? ' · register by ' + fmt(e.reg_deadline) : ''}</div>
   ${e.description ? `<div class="small" style="margin-top:4px">${esc(e.description)}</div>` : ''}</div>`;
}
function bindExamButtons() {
  $$('[data-reg]').forEach((b) => b.onclick = async () => { try { await api('POST', `/api/exams/${b.dataset.reg}/register`); toast('Registered for the exam'); route(); } catch (e) { toast(e.message, 1); } });
}
async function viewExams() {
  const ex = await api('GET', '/api/exams');
  const groups = { live: [], upcoming: [], ended: [] }; ex.exams.forEach((e) => groups[e.status].push(e));
  app.innerHTML = `<div class="head"><h2>Coding exams</h2></div>
  <div class="notice" style="margin-bottom:14px"><b>Exam rules:</b> exams run in full screen. Copy, paste and right-click are disabled. Switching tabs or windows, leaving full screen, or logging in from another device is recorded as a violation. When you reach the violation limit, your exam closes automatically.</div>
  <div class="grid g2"><div class="card"><h3>Live now</h3>${groups.live.map(examCard).join('') || '<p class="muted">No live exam.</p>'}</div>
  <div class="card"><h3>Upcoming</h3>${groups.upcoming.map(examCard).join('') || '<p class="muted">No upcoming exam.</p>'}</div>
  <div class="card"><h3>Past exams</h3>${groups.ended.map(examCard).join('') || '<p class="muted">None yet.</p>'}</div></div>`;
  bindExamButtons();
}

/* ======================================================= practice */
let PLIST = [];
async function viewPractice(id) {
  const d = await api('GET', '/api/problems'); PLIST = d.problems;
  const f = JSON.parse(store.get('vcp:pf') || '{}');
  app.innerHTML = `<div class="ws" style="grid-template-columns:300px minmax(0,1fr)">
   <div class="card" style="padding:12px"><div class="grid" style="gap:6px;grid-template-columns:1fr 1fr">
     <input id="pq" placeholder="Search" style="grid-column:1/-1" value="${esc(f.q || '')}"><select id="pl"><option value="">All levels</option>${LV.map((l) => `<option ${f.l === l ? 'selected' : ''}>${l}</option>`).join('')}</select>
     <select id="ps"><option value="">Any status</option><option value="s" ${f.s === 's' ? 'selected' : ''}>Solved</option><option value="a" ${f.s === 'a' ? 'selected' : ''}>Attempted</option><option value="n" ${f.s === 'n' ? 'selected' : ''}>Not tried</option></select>
     <select id="pk" style="grid-column:1/-1"><option value="">All package levels</option>${Object.entries(CFG.tiers || {}).map(([k, v]) => `<option value="${k}" ${f.k === k ? 'selected' : ''}>${esc(v)}</option>`).join('')}</select>
     <select id="pt" style="grid-column:1/-1"><option value="">All topics</option>${[...new Set(PLIST.map((p) => p.topic))].sort().map((t) => `<option ${f.t === t ? 'selected' : ''}>${esc(t)}</option>`).join('')}</select></div>
     <p class="small muted" id="pc" style="margin:8px 0 4px"></p><div class="plist" id="pli"></div></div>
   <div id="pw"><div class="card"><p class="muted">Choose a problem from the list.</p></div></div></div>`;
  const draw = () => {
    const q = $('#pq').value.toLowerCase(), l = $('#pl').value, s = $('#ps').value, t = $('#pt').value, k = $('#pk').value;
    store.set('vcp:pf', JSON.stringify({ q, l, s, t, k }));
    const st = (p) => p.status?.solved ? 's' : p.status ? 'a' : 'n';
    const L = PLIST.filter((p) => (!q || p.title.toLowerCase().includes(q) || p.topic.toLowerCase().includes(q) || (p.subtopic || '').toLowerCase().includes(q)) && (!l || p.difficulty === l) && (!t || p.topic === t) && (!k || p.tier === k) && (!s || st(p) === s));
    $('#pc').textContent = `${L.length} shown · ${PLIST.filter((p) => p.status?.solved).length}/${PLIST.length} solved`;
    $('#pli').innerHTML = L.map((p) => `<button class="pitem ${String(p.id) === String(id) ? 'on' : ''}" data-id="${p.id}"><span class="dot ${st(p)}"></span><span><b style="font-weight:500">${esc(p.title)}</b><br><span class="small muted">${esc(p.topic)}${p.subtopic ? ' › ' + esc(p.subtopic) : ''}${p.practice === 0 ? ' · hidden' : ''}</span></span>${pill(p.difficulty)}</button>`).join('') || '<p class="muted">No match.</p>';
  };
  ['#pq', '#pl', '#ps', '#pt', '#pk'].forEach((s) => $(s).oninput = draw);
  $('#pli').onclick = (e) => { const b = e.target.closest('[data-id]'); if (b) location.hash = 'practice/' + b.dataset.id; };
  draw();
  if (!id && PLIST[0]) id = store.get('vcp:lastp') || PLIST[0].id;
  if (id) { store.set('vcp:lastp', id); await workspace($('#pw'), id, null); draw(); }
}

function statementHTML(p, extra = '') {
  return `<div class="row"><h2 style="font-size:23px">${esc(p.title)}</h2></div>
   <div class="row small muted" style="margin:6px 0 4px">${pill(p.difficulty)}<span>${esc(p.topic)}</span><span>· ${p.marks ?? p.points} marks</span><span>· ${p.test_count} test cases</span><span>· time limit ${p.time_limit}s (C/C++)</span>${extra}</div>
   <p>${esc(p.statement)}</p><h4>Input format</h4><p>${esc(p.input_format)}</p><h4>Output format</h4><p>${esc(p.output_format)}</p>
   ${p.constraints ? `<h4>Constraints</h4><p><code>${esc(p.constraints)}</code></p>` : ''}
   ${p.samples.map((s, i) => `<h4>Sample ${i + 1}</h4><div class="samp"><div class="small muted">Input<pre class="io">${esc(s.i)}</pre></div><div class="small muted">Output<pre class="io">${esc(s.o)}</pre></div></div>`).join('')}
   <h4>Notes</h4><p class="small muted">Read from standard input and write to standard output. Print only the answer, without extra text such as "Enter a number". In Java, use <code>public class Main</code>.</p>`;
}

function resultsHTML(r, title) {
  if (r.verdict === 'CE') return `<div class="card"><b class="bad">Compilation error</b><pre class="io" style="color:var(--bad)">${esc(r.compile_error)}</pre></div>`;
  if (r.verdict === 'SUBMITTED') return `<div class="card"><b class="ok">Submitted</b><p class="muted">${esc(r.message)}</p></div>`;
  const rows = (r.results || []).map((x, i) => {
    const show = x.input !== undefined;
    return `<details class="tc" ${show && x.v !== 'AC' && x.v !== 'OK' ? 'open' : ''}><summary><span class="v-${x.v}">${VNAME[x.v] || x.v}</span><span>Test ${i + 1} <span class="muted small">${show ? (x.sample === false ? '' : '(sample)') : '(hidden)'}</span></span><span class="sp"></span><span class="small muted">${x.ms != null ? x.ms + ' ms' : ''}</span></summary>
     <div class="b">${show ? `<div class="small muted">Input</div><pre class="io">${esc(x.input)}</pre>${x.expected != null ? `<div class="small muted">Expected output</div><pre class="io">${esc(x.expected)}</pre>` : ''}<div class="small muted">Your output</div><pre class="io">${esc(x.out) || ' '}</pre>` : ''}
     ${x.err ? `<div class="small muted">Error</div><pre class="io" style="color:var(--bad)">${esc(x.err)}</pre>` : ''}${x.v === 'TLE' ? '<p class="small muted">Your program took too long. Check for an infinite loop or use a faster algorithm.</p>' : ''}${!show && !x.err && x.v !== 'TLE' ? '<p class="small muted">Hidden test case — input not shown.</p>' : ''}</div></details>`;
  }).join('');
  const head = r.total != null ? `<div class="row" style="margin-bottom:6px"><b class="${r.verdict === 'AC' ? 'ok' : 'bad'}" style="font-size:18px">${title || (r.verdict === 'AC' ? 'All tests passed' : VNAME[r.verdict] || r.verdict)}</b><span>${r.passed} / ${r.total} test cases passed</span>${r.score != null ? `<span>· <b>${r.score}</b> / ${r.marks} marks</span>` : ''}<span class="sp"></span><div style="width:180px">${bar(r.passed, r.total)}</div></div>` : '';
  return `<div class="card">${head}${rows}</div>`;
}

async function workspace(host, pid, exam) {
  const p = exam ? exam.problems.find((x) => x.id == pid) : await api('GET', '/api/problems/' + pid);
  const langs = exam ? CFG.languages.filter((l) => exam.exam.rules.languages.includes(l.id)) : CFG.languages;
  const block = exam ? exam.exam.rules.block_copy : CFG.practice_block_copy;
  const key = (l) => exam ? `vcp:x${exam.exam.id}:${pid}:${l}` : `vcp:d:${pid}:${l}`;
  let lang = store.get(exam ? `vcp:xl${exam.exam.id}` : 'vcp:lang') || (p.last?.lang) || 'c';
  if (!langs.some((l) => l.id === lang)) lang = langs[0].id;
  host.innerHTML = `<div class="ws"><div class="card stmt ${exam ? 'noselect' : ''}">${statementHTML(p, exam && p.best != null ? `<span class="ok">· your best: ${p.best} / ${p.marks}</span>` : '')}
   ${!exam && p.first_open ? `<div class="small muted" id="sw" style="margin-top:8px"></div>` : ''}
   ${!exam && p.hint_count ? `<div id="hints" style="margin-top:10px"><button class="sm" id="hb">💡 Stuck? Show hint 1 of ${p.hint_count}</button></div>` : ''}</div>
   <div><div class="edbar"><select id="lg" aria-label="Language">${langs.map((l) => `<option value="${l.id}" ${l.id === lang ? 'selected' : ''}>${esc(l.name)}</option>`).join('')}</select>
    <button class="sm" id="rs">Reset code</button><label class="ck small"><input type="checkbox" id="cu"> Custom input</label><span class="sp"></span>
    ${block ? '<span class="small muted" title="Copy and paste are disabled">🔒 copy-paste off</span>' : ''}<button class="nv" id="run">Run</button><button class="pri" id="sub">Submit</button></div>
    <div class="editor" id="ed"></div><div id="cin" hidden style="margin-top:8px"><label class="f">Custom input<textarea id="cit" rows="4" style="font-family:Consolas,monospace">${esc(p.samples[0]?.i || '')}</textarea></label></div>
    <div class="res" id="res"><p class="small muted">Run checks your code on the sample tests. Submit checks it on all test cases, including hidden ones, and records your score.</p></div></div></div>`;
  const ed = Editor($('#ed', host), {
    blockCopy: block,
    onBlocked: (w) => { toast(`${w === 'paste' ? 'Paste' : w === 'drop' ? 'Drag and drop' : 'Copy'} is disabled. Type your own code.`, 1); exam && exam.violate('copy-paste', `Tried to ${w} in the editor`); },
    onBulk: (n) => exam && exam.violate('bulk-insert', `${n} characters appeared at once in the editor`),
    onChange: (v) => store.set(key(lang), v)
  });
  const load = () => ed.set(store.get(key(lang)) ?? (p.last && p.last.lang === lang ? p.last.code : CFG.starters[lang]));
  load();
  if (!exam && p.first_open) {
    const sw = $('#sw', host), mm = (sec) => `${Math.floor(sec / 60)} min ${Math.floor(sec % 60)} s`;
    const tick = () => { if (!sw.isConnected) return; sw.textContent = p.solved_at ? `✅ Solved in ${mm(Math.max(0, p.solved_at - p.first_open))} (from first opening this question)` : `⏱ ${mm(Math.max(0, Date.now() / 1000 - p.first_open))} since you first opened this question — try to solve it within ${p.difficulty === 'Easy' ? 15 : p.difficulty === 'Medium' ? 30 : 45} min`; };
    tick(); if (!p.solved_at) timers.push(setInterval(tick, 1000));
  }
  $('#lg', host).onchange = () => { lang = $('#lg', host).value; store.set(exam ? `vcp:xl${exam.exam.id}` : 'vcp:lang', lang); load(); };
  $('#rs', host).onclick = () => { if ($('#rs', host).dataset.sure) { ed.set(CFG.starters[lang]); store.set(key(lang), ed.get()); $('#rs', host).textContent = 'Reset code'; delete $('#rs', host).dataset.sure; } else { $('#rs', host).dataset.sure = 1; $('#rs', host).textContent = 'Click again to reset'; setTimeout(() => { $('#rs', host).textContent = 'Reset code'; delete $('#rs', host).dataset.sure; }, 3000); } };
  $('#cu', host).onchange = () => $('#cin', host).hidden = !$('#cu', host).checked;
  const busy = (b) => { $('#run', host).disabled = $('#sub', host).disabled = b; };
  let hn = 0;
  if ($('#hb', host)) $('#hb', host).onclick = async () => { try { const r = await api('GET', `/api/problems/${p.id}/hint/${hn}`); $('#hb', host).insertAdjacentHTML('beforebegin', `<div class="notice" style="margin:6px 0"><b>Hint ${hn + 1}:</b> ${esc(r.hint)}</div>`); hn++; if (hn >= r.total) $('#hb', host).remove(); else $('#hb', host).textContent = `💡 Show hint ${hn + 1} of ${r.total}`; } catch (e) { toast(e.message, 1); } };
  $('#run', host).onclick = async () => {
    busy(true); $('#res', host).innerHTML = '<div class="card"><b>Compiling and running…</b></div>';
    try {
      const body = { problem_id: p.id, lang, code: ed.get(), exam_id: exam?.exam.id };
      if ($('#cu', host).checked) body.custom = $('#cit', host).value;
      const r = await api('POST', '/api/run', body);
      if (body.custom !== undefined && r.verdict !== 'CE') r.results.forEach((x) => { x.sample = false; });
      $('#res', host).innerHTML = resultsHTML(r, body.custom !== undefined ? 'Custom input run' : (r.verdict === 'AC' ? 'Sample tests passed' : null));
    } catch (e) { $('#res', host).innerHTML = `<div class="card bad">${esc(e.message)}</div>`; }
    busy(false);
  };
  $('#sub', host).onclick = async () => {
    busy(true); $('#res', host).innerHTML = '<div class="card"><b>Judging on all test cases…</b> <span class="muted">this can take a few seconds</span></div>';
    try {
      const r = await api('POST', '/api/submit', { problem_id: p.id, lang, code: ed.get(), exam_id: exam?.exam.id });
      $('#res', host).innerHTML = resultsHTML(r);
      if (exam && r.score != null) { p.best = Math.max(p.best || 0, r.score); exam.refreshNav && exam.refreshNav(); }
      if (!exam) { const it = PLIST.find((x) => x.id == p.id); if (it) it.status = { solved: (it.status?.solved) || r.verdict === 'AC', best: r.score }; }
    } catch (e) { $('#res', host).innerHTML = `<div class="card bad">${esc(e.message)}</div>`; }
    busy(false);
  };
}

/* ======================================================= exam room */
async function viewExam(eid) {
  const ex = (await api('GET', '/api/exams')).exams.find((e) => e.id == eid);
  if (!ex) { app.innerHTML = '<div class="card">Exam not found.</div>'; return; }
  if (ex.finished) { location.hash = 'result/' + eid; return; }
  const r = ex.rules, remote = r.mode === 'remote' || r.webcam;
  const warnings = Math.max(0, r.max_violations - 1);
  app.innerHTML = `<div class="card" style="max-width:820px;margin:10px auto"><h2>${esc(ex.title)}</h2><p class="muted">${fmt(ex.start_ts)} – ${fmt(ex.end_ts)} · ${ex.questions} question(s) · ${ex.total_marks} marks · ${remote ? '<b>Remote proctored exam (webcam)</b>' : 'Lab exam'}</p>
   ${ex.description ? `<p>${esc(ex.description)}</p>` : ''}
   <h3 style="margin-top:14px">Exam rules</h3><ol style="line-height:1.8">
    <li>The exam opens in <b>full screen</b>. Do not leave full screen until you finish.</li>
    <li><b>Do not minimise the window or switch to another tab, window or application.</b></li>
    <li><b>Copy, paste, cut, drag-and-drop and right-click are disabled.</b> Attempts are recorded.</li>
    ${remote ? `<li><b>Your webcam stays on for the whole exam.</b> Photos are taken at regular intervals and whenever a violation happens. Sit alone, facing the camera, in a well-lit room. Covering or turning off the camera, leaving the frame, or another person appearing is recorded.</li>` : ''}
    ${r.single_screen ? '<li>Only one screen is allowed. Disconnect extra monitors before starting.</li>' : ''}
    ${r.noise ? '<li>Loud talking or noise near you is logged for the trainer to review.</li>' : ''}
    <li>Logging in from another device or re-opening the exam is recorded.</li>
    <li><b>You get ${warnings} warning(s). The next violation after that TERMINATES your exam for malpractice</b>, and a malpractice report is sent to the Training &amp; Placement cell.</li>
    <li>Allowed languages: ${r.languages.map(langName).join(', ')}. Your best submission for each question counts. The exam ends automatically when the timer reaches zero.</li></ol>
   ${remote ? `<div class="card" style="background:#f6f8fc"><h3>System check</h3><div class="grid g2"><div><video id="pv" autoplay muted playsinline style="width:100%;max-width:340px;border-radius:8px;background:#000;aspect-ratio:4/3"></video></div><div id="chk" class="small"></div></div>
     <div class="row" style="margin-top:8px"><button class="nv" id="cam">Turn on camera &amp; check</button><button id="snapid" disabled>Capture my identity photo</button></div></div>` : ''}
   <label class="ck" style="margin:12px 0"><input type="checkbox" id="agree"> I have read the rules and will not use unfair means.</label>
   <div class="row"><button class="pri" id="go" disabled>${ex.started ? 'Resume exam (recorded as a violation)' : 'Start exam in full screen'}</button><a href="#exams"><button>Back</button></a></div><p id="msg" class="bad"></p></div>`;
  let stream = null, idPhoto = null, checksOk = !remote;
  const upd = () => $('#go').disabled = !($('#agree').checked && checksOk);
  $('#agree').onchange = upd;
  if (remote) {
    const line = (ok, t) => `<div class="${ok ? 'ok' : 'bad'}">${ok ? '✓' : '✗'} ${t}</div>`;
    const base = () => {
      const c = [];
      c.push(line(window.isSecureContext, window.isSecureContext ? 'Secure connection (HTTPS)' : 'Not a secure (HTTPS) connection — the webcam cannot work. Ask your trainer for the HTTPS link.'));
      const br = /Chrome|Edg\//.test(navigator.userAgent) && !/OPR|SamsungBrowser/.test(navigator.userAgent);
      c.push(line(br, br ? 'Supported browser (Chrome / Edge)' : 'Please use Google Chrome or Microsoft Edge'));
      if (r.single_screen) c.push(line(window.screen.isExtended !== true, window.screen.isExtended ? 'More than one screen detected — disconnect the extra monitor' : 'Single screen'));
      return c;
    };
    $('#chk').innerHTML = base().join('');
    $('#cam').onclick = async () => {
      try {
        stream = await navigator.mediaDevices.getUserMedia({ video: { width: 640, height: 480, facingMode: 'user' }, audio: !!r.noise });
        $('#pv').srcObject = stream; $('#snapid').disabled = false;
        $('#chk').innerHTML = base().join('') + line(true, 'Camera is working') + (r.noise ? line(stream.getAudioTracks().length > 0, 'Microphone is working') : '') + line(false, 'Identity photo not captured yet');
      } catch (e) { $('#chk').innerHTML = base().join('') + line(false, 'Camera permission denied or no camera found. Allow camera access in the browser and try again.'); }
    };
    $('#snapid').onclick = async () => {
      idPhoto = grab($('#pv'), 480);
      const bright = brightness($('#pv'));
      const okAll = base().every((x) => x.includes('class="ok"')) && bright > 35;
      $('#chk').innerHTML = base().join('') + line(true, 'Camera is working') + line(bright > 35, bright > 35 ? 'Identity photo captured' : 'Photo is too dark — sit in a well-lit place and capture again');
      checksOk = okAll; upd();
    };
  }
  $('#go').onclick = async () => {
    try { if (r.fullscreen && document.documentElement.requestFullscreen) await document.documentElement.requestFullscreen(); } catch {}
    try {
      const d = await api('POST', `/api/exams/${eid}/start`);
      if (remote && idPhoto) api('POST', `/api/exams/${eid}/snapshot`, { image: idPhoto, kind: 'id', note: ex.started ? 'Identity photo on re-entry' : 'Identity photo before start' }).catch(() => {});
      examRoom(d, stream);
    } catch (e) { $('#msg').textContent = e.message; if (document.fullscreenElement) document.exitFullscreen().catch(() => {}); }
  };
}
function grab(video, w = 320) {
  const c = document.createElement('canvas'); const h = Math.round(w * (video.videoHeight || 480) / (video.videoWidth || 640));
  c.width = w; c.height = h; c.getContext('2d').drawImage(video, 0, 0, w, h); return c.toDataURL('image/jpeg', 0.6);
}
function brightness(video) {
  const c = document.createElement('canvas'); c.width = 64; c.height = 48; const g = c.getContext('2d'); g.drawImage(video, 0, 0, 64, 48);
  const d = g.getImageData(0, 0, 64, 48).data; let s = 0, s2 = 0; const n = d.length / 4;
  for (let i = 0; i < d.length; i += 4) { const y = 0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2]; s += y; s2 += y * y; }
  const m = s / n; brightness.sd = Math.sqrt(Math.max(0, s2 / n - m * m)); return m;
}

function examRoom(d, stream) {
  clearTimers(); document.body.classList.add('exam');
  const E = d.exam, R = E.rules; let vio = d.violations, ended = false, cur = d.problems[0]?.id;
  const remote = R.mode === 'remote' || R.webcam;
  const offset = d.server_time - Date.now() / 1000;
  const exam = { exam: E, problems: d.problems };
  const warns = Math.max(0, R.max_violations - 1);
  app.innerHTML = `<div class="wm" aria-hidden="true">${Array(80).fill(esc(d.student.roll)).map((x) => `<span>${x}</span>`).join('')}</div>
   <div class="xbar"><span class="t">${esc(E.title)}</span><span class="small">${esc(d.student.name)} · ${esc(d.student.roll)}</span><span class="sp"></span>
    ${remote ? '<span class="vio" id="camst">● camera</span>' : ''}<span class="vio" id="xv"></span><span class="clock" id="clk">--:--</span><button class="pri" id="fin">Finish exam</button></div>
   <div class="xbody"><div class="qnav" id="qn"></div><div id="qw"></div></div><div id="lk"></div>
   ${remote ? '<video id="cv" autoplay muted playsinline style="position:fixed;right:12px;bottom:12px;width:150px;border-radius:8px;border:3px solid var(--ok);z-index:30;background:#000"></video>' : ''}`;
  const showV = () => { $('#xv').textContent = `Warnings: ${Math.min(vio, warns)} / ${warns}`; $('#xv').style.background = vio ? 'var(--red)' : ''; };
  showV();
  const nav = () => { $('#qn').innerHTML = `<div class="small muted" style="margin-bottom:6px">Questions</div>` + d.problems.map((p, i) => `<button data-q="${p.id}" class="${p.id == cur ? 'on' : ''}">Q${i + 1}. ${esc(p.title)}<br><span class="small" style="opacity:.8">${p.marks} marks${p.best != null ? ' · scored ' + p.best : ''}</span></button>`).join(''); };
  exam.refreshNav = nav; nav();
  $('#qn').onclick = (e) => { const b = e.target.closest('[data-q]'); if (b) { cur = +b.dataset.q; nav(); workspace($('#qw'), cur, exam); } };
  // ---- webcam
  let cv = null, camOk = true;
  const snap = (kind, note) => { if (!remote || !cv || !cv.videoWidth) return; api('POST', `/api/exams/${E.id}/snapshot`, { image: grab(cv), kind, note }).catch(() => {}); };
  if (remote) {
    cv = $('#cv');
    const start = async () => {
      try { if (!stream || !stream.active) stream = await navigator.mediaDevices.getUserMedia({ video: { width: 640, height: 480 }, audio: !!R.noise }); cv.srcObject = stream;
        stream.getVideoTracks().forEach((t) => t.onended = () => { camOk = false; exam.violate('camera-off', 'Your camera was turned off or disconnected'); }); camOk = true; }
      catch { camOk = false; exam.violate('camera-off', 'Camera access was blocked or the camera is not available'); }
    };
    start();
    cleanup.push(() => stream && stream.getTracks().forEach((t) => t.stop()));
    const fd = ('FaceDetector' in window && R.face_check) ? new window.FaceDetector({ fastMode: true, maxDetectedFaces: 3 }) : null;
    let noFace = 0, many = 0, dark = 0;
    timers.push(setInterval(async () => {
      if (ended) return;
      const live = stream && stream.getVideoTracks().some((t) => t.readyState === 'live' && t.enabled);
      $('#camst').textContent = live ? '● camera on' : '● camera OFF'; $('#camst').style.background = live ? '' : 'var(--red)'; cv.style.borderColor = live ? 'var(--ok)' : 'var(--red)';
      if (!live) { if (camOk) { camOk = false; exam.violate('camera-off', 'Your camera stopped sending video'); } start(); return; }
      if (!cv.videoWidth) return;
      const b = brightness(cv);
      if (b < 22 || brightness.sd < 6) { if (++dark === 2) { snap('event', 'Camera dark or covered'); exam.violate('camera-blocked', 'Your camera seems covered or the room is too dark'); } } else dark = 0;
      if (fd) {
        try { const faces = await fd.detect(cv);
          if (faces.length === 0) { if (++noFace === 3) { snap('event', 'No face visible'); exam.violate('no-face', 'Your face is not visible to the camera'); noFace = 0; } } else noFace = 0;
          if (faces.length > 1) { if (++many === 2) { snap('event', `${faces.length} faces visible`); exam.violate('multiple-faces', 'More than one person is visible on camera'); many = 0; } } else many = 0;
        } catch {}
      }
    }, 5000));
    const per = Math.max(10, +R.snap_interval || 30) * 1000;
    setTimeout(() => snap('periodic', 'Start of exam'), 3000);
    timers.push(setInterval(() => snap('periodic', ''), per));
    if (R.noise && stream && stream.getAudioTracks().length && window.AudioContext) {
      try { const ac = new AudioContext(), an = ac.createAnalyser(); ac.createMediaStreamSource(stream).connect(an); an.fftSize = 512; const buf = new Uint8Array(an.fftSize); let loud = 0, lastLog = 0;
        timers.push(setInterval(() => { an.getByteTimeDomainData(buf); let s2 = 0; for (const v of buf) s2 += (v - 128) ** 2; const rms = Math.sqrt(s2 / buf.length);
          if (rms > 18) { if (++loud >= 6 && Date.now() - lastLog > 60000) { lastLog = Date.now(); loud = 0; snap('event', 'Sustained talking/noise'); api('POST', `/api/exams/${E.id}/violation`, { type: 'info', detail: 'Sustained talking or noise detected (logged, not counted)' }).catch(() => {}); } } else loud = Math.max(0, loud - 1); }, 500));
        cleanup.push(() => ac.close()); } catch {}
    }
  }
  if (R.single_screen) timers.push(setInterval(() => { if (window.screen.isExtended === true) exam.violate('extra-screen', 'A second monitor was connected'); }, 15000));
  let lastV = 0;
  exam.violate = async (type, detail) => {
    if (ended) return; const now = Date.now(); if (now - lastV < 2500) return; lastV = now;
    snap('event', detail);
    try {
      const r = await api('POST', `/api/exams/${E.id}/violation`, { type, detail });
      vio = r.violations; showV();
      if (r.ended) return finish('malpractice');
      const left = R.max_violations - vio;
      warn(`<h2 class="bad">⚠ Warning ${vio} of ${warns}</h2><p><b>${esc(detail)}.</b></p><p>This has been recorded with the time${remote ? ' and a camera photo' : ''}.</p>
        <p class="bad"><b>${left <= 1 ? 'This was your LAST warning. The next violation will terminate your exam for malpractice.' : `${left - 1} warning(s) left. After that, your exam will be terminated for malpractice.`}</b></p>`);
    } catch (e) { if (/ended|No active/.test(e.message)) finish('ended'); }
  };
  function warn(html, btn = 'Return to the exam') {
    $('#lk').innerHTML = `<div class="lock"><div class="card">${html}<button class="pri" id="back" style="margin-top:10px">${btn}</button></div></div>`;
    $('#back').onclick = async () => { try { if (R.fullscreen && !document.fullscreenElement) await document.documentElement.requestFullscreen(); } catch {} $('#lk').innerHTML = ''; };
  }
  const on = (t, ev, f, o) => { t.addEventListener(ev, f, o); cleanup.push(() => t.removeEventListener(ev, f, o)); };
  on(document, 'visibilitychange', () => { if (document.hidden) exam.violate('tab-switch', 'You minimised the exam window or switched to another tab'); });
  on(window, 'blur', () => setTimeout(() => { if (!document.hidden && !document.hasFocus()) exam.violate('window-blur', 'The exam window lost focus (another window or app was opened)'); }, 300));
  on(document, 'fullscreenchange', () => { if (R.fullscreen && !document.fullscreenElement && !ended) { exam.violate('fullscreen-exit', 'You left full-screen mode'); setTimeout(() => { if (!document.fullscreenElement && !ended && !$('#lk').innerHTML) warn('<h2>Full screen required</h2><p>The exam must stay in full screen.</p>', 'Re-enter full screen'); }, 600); } });
  ['copy', 'cut', 'paste'].forEach((ev) => on(document, ev, (e) => { if (R.block_copy && !e.target.closest?.('.editor')) { e.preventDefault(); exam.violate('copy-paste', `Tried to ${ev} on the exam page`); } }));
  on(document, 'contextmenu', (e) => e.preventDefault());
  on(document, 'keydown', (e) => {
    const k = e.key.toLowerCase(), mod = e.ctrlKey || e.metaKey;
    if (k === 'f12' || (mod && e.shiftKey && ['i', 'j', 'c', 'k'].includes(k)) || (mod && k === 'u')) { e.preventDefault(); exam.violate('devtools', 'Tried to open developer tools or view the page source'); }
    else if (k === 'printscreen') { exam.violate('screenshot', 'Pressed the Print Screen key'); }
    else if (mod && ['s', 'p', 'f'].includes(k)) e.preventDefault();
  }, true);
  on(window, 'beforeunload', (e) => { if (!ended) { e.preventDefault(); e.returnValue = ''; } });
  const tick = () => {
    const left = Math.max(0, Math.round(E.end_ts - (Date.now() / 1000 + offset)));
    const h = Math.floor(left / 3600), m = Math.floor(left % 3600 / 60), s = left % 60;
    $('#clk').textContent = (h ? h + ':' : '') + String(m).padStart(2, '0') + ':' + String(s).padStart(2, '0');
    $('#clk').classList.toggle('low', left <= 300);
    if (left === 300) toast('5 minutes left. Submit your best solutions now.');
    if (left <= 0 && !ended) finish('time');
  };
  tick(); timers.push(setInterval(tick, 1000));
  timers.push(setInterval(async () => { try { const h = await api('POST', `/api/exams/${E.id}/heartbeat`); if (h.finished && !ended) finish(h.reason || 'ended'); vio = h.violations; showV(); } catch {} }, 20000));
  $('#fin').onclick = () => { warn(`<h2>Finish the exam?</h2><p>You cannot return after finishing. Make sure you have pressed <b>Submit</b> on every question you solved.</p><div class="row" style="justify-content:center"><button class="pri" id="sure">Yes, finish now</button></div>`, 'Continue the exam'); $('#sure').onclick = () => finish('submitted'); };
  async function finish(reason) {
    if (ended) return; ended = true; clearTimers();
    let r = null; try { r = await api('POST', `/api/exams/${E.id}/finish`, { reason }); } catch {}
    if (r && (r.reason === 'malpractice' || r.reason === 'violations')) reason = 'malpractice';
    if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
    document.body.classList.remove('exam');
    if (reason === 'malpractice') { app.innerHTML = malpracticeReport(r, E.title); return; }
    const msg = { time: 'Time is up. Your exam has been submitted automatically.', submitted: 'You have finished the exam.', 'ended-by-trainer': 'Your exam was ended by the trainer.' }[reason] || 'Your exam has ended.';
    app.innerHTML = `<div class="lock" style="position:static;min-height:100vh"><div class="card"><h2>Exam submitted</h2><p>${esc(msg)}</p>
      ${r && r.visible ? `<p style="font-size:22px">Score: <b>${r.score}</b> / ${r.total}</p>` : '<p class="muted">Results will be published by the Training & Placement cell.</p>'}
      <p class="small muted">Warnings recorded: ${r ? r.violations : vio}</p><a href="#home"><button class="nv">Go to dashboard</button></a></div></div>`;
  }
  workspace($('#qw'), cur, exam);
}
function malpracticeReport(r, title) {
  const ev = (r && r.events || []).filter((x) => x.counted);
  return `<div class="lock" style="position:static;min-height:100vh;background:#5c0716"><div class="card" style="max-width:720px;text-align:left;border:4px solid var(--red)">
    <h2 class="bad" style="font-size:30px;text-align:center">⛔ MALPRACTICE ATTEMPT DETECTED</h2>
    <p style="text-align:center;font-size:17px"><b>Your exam has been terminated.</b> You received ${Math.max(0, (r?.max_violations || 4) - 1)} warning(s) and continued to break the exam rules.</p>
    <table style="margin:10px 0"><tr><th>Exam</th><td>${esc(r?.title || title)}</td></tr><tr><th>Student</th><td>${esc(r?.student?.name || '')} · ${esc(r?.student?.roll || '')} · ${esc(r?.student?.branch || '')}</td></tr>
     <tr><th>Status</th><td class="bad"><b>Terminated — malpractice</b></td></tr>${r && r.visible ? `<tr><th>Score at termination</th><td>${r.score} / ${r.total}</td></tr>` : ''}</table>
    <h3>Final report — recorded violations</h3><table><tr><th>#</th><th>Time</th><th>Violation</th></tr>${ev.map((x, i) => `<tr><td>${i + 1}</td><td>${new Date(x.ts * 1000).toLocaleTimeString()}</td><td class="bad">${esc(x.detail || x.type)}</td></tr>`).join('') || '<tr><td colspan="3">—</td></tr>'}</table>
    <p class="small" style="margin-top:10px">This report, with timestamps${r && r.events?.length ? ' and camera photos where enabled' : ''}, has been sent to the Training &amp; Placement cell. You cannot re-enter this exam. Contact your trainer if you believe this is a mistake.</p>
    <div style="text-align:center"><a href="#home"><button class="nv">Close and go to dashboard</button></a></div></div></div>`;
}

async function viewResult(eid) {
  const r = await api('GET', `/api/exams/${eid}/result`);
  if (r.reason === 'malpractice' || r.reason === 'violations') { app.innerHTML = malpracticeReport(r, r.title); return; }
  app.innerHTML = `<div class="card" style="max-width:760px;margin:10px auto"><h2>${esc(r.title)} — your result</h2>
   <p class="muted">${r.finished ? 'Finished' : 'Not finished'}${r.reason ? ' · ' + esc(r.reason) : ''} · warnings: ${r.violations}</p>
   ${r.visible ? `<p style="font-size:24px">Score <b>${r.score}</b> / ${r.total}</p><table><tr><th>Question</th><th>Tests passed</th><th>Score</th></tr>${r.rows.map((x) => `<tr><td>${esc(x.title)}</td><td>${x.attempted ? x.passed + '/' + x.total : 'not attempted'}</td><td>${x.score} / ${x.marks}</td></tr>`).join('')}</table>` : '<p class="muted">Scores will be visible after the exam ends.</p>'}
   <p><a href="#home">Back to dashboard</a></p></div>`;
}

async function viewProfile() {
  app.innerHTML = `<div class="grid g2" style="max-width:900px"><div class="card"><h3>My details</h3><table>${[['Name', ME.name], ['Roll number', ME.roll], ['Branch', ME.branch], ['Section', ME.section], ['Year', ME.year], ['Email', ME.email], ['Phone', ME.phone]].map(([a, b]) => `<tr><th>${a}</th><td>${esc(b || '—')}</td></tr>`).join('')}</table><p class="small muted">To correct your details, contact the Training & Placement cell.</p></div>
   <form class="card" id="pw"><h3>Change password</h3><label class="f">Current password<input type="password" name="old" required></label><label class="f" style="margin-top:8px">New password<input type="password" name="new" required minlength="6"></label><button class="pri" style="margin-top:10px">Update password</button></form></div>`;
  $('#pw').onsubmit = async (e) => { e.preventDefault(); try { await api('POST', '/api/me/password', Object.fromEntries(new FormData(e.target))); toast('Password updated'); e.target.reset(); } catch (er) { toast(er.message, 1); } };
}

/* ======================================================= ADMIN: dashboard */
async function aDash() {
  const [d, cf] = await Promise.all([api('GET', '/api/admin/dashboard'), api('GET', '/api/config')]);
  const lan = `${location.protocol}//${location.host}`;
  const mx = Math.max(1, ...d.activity.map((x) => x.active)), ms = Math.max(1, ...d.activity.map((x) => x.subs));
  app.innerHTML = `<div class="head"><div><h2>Training & Placement dashboard</h2><p class="muted">${esc(CFG.college)}</p></div><div class="row"><a href="#a-exam/new"><button class="pri">Schedule an exam</button></a><a href="#a-problem/new"><button class="nv">Add a question</button></a></div></div>
  <div class="card row" style="margin-bottom:14px;flex-wrap:wrap;gap:6px 22px"><span>🏫 <b>In college:</b> <code>${esc(lan)}</code></span><span>🏠 <b>From home:</b> ${cf.home_link ? `<a href="${esc(cf.home_link)}" target="_blank"><code>${esc(cf.home_link)}</code></a>` : '<span class="muted small">not active — run <code>autostart\\start_home_access_windows.bat</code> (see guide section 14)</span>'}</span></div>
  ${d.live.length ? `<div class="card" style="border-color:var(--red);margin-bottom:14px"><h3 class="bad">Live now</h3>${d.live.map((e) => `<div class="row"><b>${esc(e.title)}</b><span>${e.attended} of ${e.registered} registered students have started</span><span class="sp"></span><a href="#a-report/${e.id}/live"><button class="pri sm">Open live monitor</button></a></div>`).join('')}</div>` : ''}
  ${d.malpractice.length ? `<div class="card" style="border-color:var(--red);margin-bottom:14px"><div class="row"><h3 class="bad">⛔ Malpractice terminations · last 30 days (${d.malpractice_count})</h3><span class="sp"></span><span class="small muted">${d.warned_30} attempt(s) received at least one warning</span></div>
   <div class="scroll"><table><tr><th>When</th><th>Student</th><th>Branch</th><th>Exam</th><th>Violations</th><th>Main violations</th><th></th></tr>${d.malpractice.map((m) => `<tr><td class="small">${fmt(m.finished)}</td><td>${esc(m.name)} <span class="small muted">${esc(m.roll)}</span></td><td>${esc(m.branch)}</td><td>${esc(m.title)}</td><td class="bad">${m.violations}</td><td class="small">${m.types.map(esc).join(', ')}</td><td><a href="#a-report/${m.exam_id}/malpractice"><button class="sm">Report</button></a></td></tr>`).join('')}</table></div></div>` : ''}
  <div class="tiles"><div class="tile"><span>Registered students</span><b>${d.students}</b><span>${d.pending ? `<a href="#a-students">${d.pending} awaiting approval</a>` : 'all approved'}</span></div>
   <div class="tile o"><span>Active this week</span><b>${d.active_week}</b><span>${d.students ? Math.round(100 * d.active_week / d.students) : 0}% of students</span></div>
   <div class="tile g"><span>Submissions today</span><b>${d.subs_today}</b><span>practice + exams</span></div>
   <div class="tile r"><span>Question bank</span><b>${d.problems}</b><span>${d.exams_total} exams · ${d.upcoming} upcoming</span></div></div>
  <div class="grid g2">
   <div class="card"><h3>Daily active students · last 14 days</h3><div class="cols">${d.activity.map((x) => `<div title="${x.day}: ${x.active} students, ${x.subs} submissions"><span>${x.active || ''}</span><i style="height:${100 * x.active / mx}px"></i><span>${x.day.slice(8)}</span></div>`).join('')}</div>
    <h3 style="margin-top:12px">Submissions per day</h3><div class="cols" style="height:90px">${d.activity.map((x) => `<div title="${x.subs}"><i class="r" style="height:${60 * x.subs / ms}px"></i><span>${x.day.slice(8)}</span></div>`).join('')}</div></div>
   <div class="card"><h3>Recent exams</h3>${d.exams.length ? `<table><tr><th>Exam</th><th>Status</th><th>Attendance</th><th>Avg score</th></tr>${d.exams.map((e) => `<tr class="click" data-href="#a-report/${e.id}"><td>${esc(e.title)}<div class="small muted">${fmt(e.start_ts)}</div></td><td>${stpill(e.status)}</td><td>${e.attended}/${e.registered}</td><td>${e.avg_pct}%</td></tr>`).join('')}</table>` : '<p class="muted">No exams yet. <a href="#a-exam/new">Schedule the first one</a>.</p>'}</div>
   <div class="card"><div class="row"><h3>Top practice performers</h3><span class="sp"></span><a href="#a-rank" class="small">Full rankings →</a></div>${d.top.length ? `<table><tr><th>#</th><th>Student</th><th>Branch</th><th>Solved</th></tr>${d.top.map((t, i) => `<tr class="click" data-href="#a-student/${t.id}"><td>${i + 1}</td><td>${esc(t.name)}<div class="small muted">${esc(t.roll)}</div></td><td>${esc(t.branch)}</td><td><b>${t.solved}</b></td></tr>`).join('')}</table>` : '<p class="muted">No practice yet.</p>'}</div>
   <div class="card"><h3>Students by branch</h3>${Object.entries(d.branches).sort().map(([b, n]) => `<div class="hrow"><span>${esc(b)}</span>${bar(n, d.students, 'var(--navy2)')}<span>${n}</span></div>`).join('') || '<p class="muted">No students yet. Students register at this site, or you can import them from the Students page.</p>'}</div>
  </div>`;
}
document.addEventListener('click', (e) => { const r = e.target.closest('[data-href]'); if (r && !e.target.closest('button,a')) location.hash = r.dataset.href.slice(1); });

/* ======================================================= ADMIN: students */
async function aStudents() {
  const d = await api('GET', '/api/admin/students');
  let sk = 'roll', sd = 1;
  app.innerHTML = `<div class="head"><h2>Students</h2><div class="row"><button id="imp" class="nv">Import from CSV</button><button id="exp">Export CSV</button></div></div>
   <div class="row" style="margin-bottom:10px"><input id="q" placeholder="Search name / roll"><select id="b"><option value="">All branches</option>${d.branches.map((b) => `<option>${esc(b)}</option>`).join('')}</select>
   <select id="s"><option value="">All statuses</option><option value="active">Active</option><option value="pending">Pending approval</option><option value="blocked">Blocked</option></select><span class="muted small" id="cnt"></span></div>
   <div class="tscroll"><table><thead><tr>${[['roll', 'Roll'], ['name', 'Name'], ['branch', 'Branch'], ['section', 'Sec'], ['status', 'Status'], ['practice_solved', 'Solved'], ['practice_subs', 'Submissions'], ['active_days_30', 'Active days (30)'], ['exams_attended', 'Exams attended'], ['last_practice', 'Last practice']].map(([k, l]) => `<th class="s" data-k="${k}">${l}</th>`).join('')}<th>Actions</th></tr></thead><tbody id="tb"></tbody></table></div>`;
  const draw = () => {
    const q = $('#q').value.toLowerCase(), b = $('#b').value, s = $('#s').value;
    const L = d.students.filter((x) => (!q || x.name.toLowerCase().includes(q) || x.roll.toLowerCase().includes(q)) && (!b || x.branch === b) && (!s || x.status === s))
      .sort((a, c) => { const x = a[sk] ?? '', y = c[sk] ?? ''; return (typeof x === 'number' ? x - y : String(x).localeCompare(String(y))) * sd; });
    $('#cnt').textContent = `${L.length} students`;
    $('#tb').innerHTML = L.map((x) => `<tr class="click" data-href="#a-student/${x.id}"><td>${esc(x.roll)}</td><td>${esc(x.name)}</td><td>${esc(x.branch)}</td><td>${esc(x.section)}</td><td class="${x.status === 'active' ? 'ok' : x.status === 'pending' ? 'warn' : 'bad'}">${x.status}</td><td><b>${x.practice_solved}</b></td><td>${x.practice_subs}</td><td>${x.active_days_30}</td><td>${x.exams_attended}/${x.exams_registered}</td><td>${ago(x.last_practice)}</td>
      <td class="row" style="gap:4px;flex-wrap:nowrap">${x.status !== 'active' ? `<button class="sm" data-st="${x.id}" data-v="active">Approve</button>` : `<button class="sm" data-st="${x.id}" data-v="blocked">Block</button>`}<button class="sm" data-pw="${x.id}">Reset password</button></td></tr>`).join('') || '<tr><td colspan="11" class="muted">No students.</td></tr>';
  };
  ['#q', '#b', '#s'].forEach((s) => $(s).oninput = draw);
  $$('th.s').forEach((th) => th.onclick = () => { if (sk === th.dataset.k) sd *= -1; else { sk = th.dataset.k; sd = typeof d.students[0]?.[sk] === 'number' ? -1 : 1; } draw(); });
  $('#tb').onclick = async (e) => {
    const st = e.target.closest('[data-st]'), pw = e.target.closest('[data-pw]');
    if (st) { await api('PUT', '/api/admin/students/' + st.dataset.st, { status: st.dataset.v }); d.students.find((x) => x.id == st.dataset.st).status = st.dataset.v; draw(); toast('Updated'); }
    if (pw) dialog(`<h3>Reset password</h3><p class="muted small">The student will be logged out and can log in with the new password.</p><label class="f">New password<input id="np" value="${esc(d.students.find((x) => x.id == pw.dataset.pw).roll)}"></label><div class="row" style="margin-top:12px"><button class="pri" id="ok">Set password</button><button data-close>Cancel</button></div>`,
      (b) => $('#ok', b).onclick = async () => { try { await api('PUT', '/api/admin/students/' + pw.dataset.pw, { password: $('#np', b).value }); closeDialog(); toast('Password reset'); } catch (er) { toast(er.message, 1); } });
  };
  $('#exp').onclick = () => dl('/api/admin/export/students.csv');
  $('#imp').onclick = () => dialog(`<h3>Import students</h3><p class="small muted">Paste CSV with a header row. Required columns: <code>roll,name</code>. Optional: <code>branch,section,year,email,phone,password</code>. If no password is given, the roll number becomes the password.</p>
    <textarea id="csv" rows="10" style="width:100%;font-family:Consolas,monospace">roll,name,branch,section,year\n22NM1A0501,Student Name,CSE,A,IV</textarea><input type="file" id="cf" accept=".csv,text/csv" style="margin-top:6px"><div class="row" style="margin-top:12px"><button class="pri" id="go">Import</button><button data-close>Cancel</button></div><p id="m" class="small"></p>`,
    (b) => { $('#cf', b).onchange = async () => { $('#csv', b).value = await $('#cf', b).files[0].text(); };
      $('#go', b).onclick = async () => { try { const r = await api('POST', '/api/admin/students/import', { csv: $('#csv', b).value }); $('#m', b).innerHTML = `<span class="ok">Imported ${r.imported} student(s).</span> ${r.skipped.length ? 'Skipped (already exist): ' + esc(r.skipped.join(', ')) : ''}`; setTimeout(() => { closeDialog(); route(); }, 1500); } catch (er) { $('#m', b).innerHTML = `<span class="bad">${esc(er.message)}</span>`; } }; });
  draw();
}
async function aStudent(id) {
  const d = await api('GET', '/api/admin/students/' + id); const u = d.user;
  const prac = d.submissions.filter((s) => !s.exam_id);
  const solved = new Set(prac.filter((s) => s.verdict === 'AC').map((s) => s.problem_id));
  const ex = d.exams.filter((e) => e.status !== 'upcoming');
  const att = ex.filter((e) => e.attended).length;
  app.innerHTML = `<div class="head"><div><h2>${esc(u.name)}</h2><p class="muted">${esc(u.roll)} · ${esc(u.branch)} ${esc(u.section || '')} · ${esc(u.year || '')} · ${esc(u.email || '')} ${esc(u.phone || '')} · registered ${fmt(u.created)}</p></div><a href="#a-students"><button>All students</button></a></div>
   <div class="tiles"><div class="tile r"><span>Practice problems solved</span><b>${solved.size}</b><span>${prac.length} practice submissions</span></div><div class="tile g"><span>Exam attendance</span><b>${ex.length ? Math.round(100 * att / ex.length) : 0}%</b><span>${att} of ${ex.length} exams</span></div>
    <div class="tile"><span>Active days</span><b>${d.activity.length}</b><span>last active ${d.activity[0]?.day || '—'}</span></div><div class="tile o"><span>Average exam score</span><b>${att ? Math.round(ex.filter((e) => e.attended).reduce((s, e) => s + 100 * e.score / (e.total || 1), 0) / att) : 0}%</b><span>in attended exams</span></div></div>
   <div class="grid g2"><div class="card"><h3>Exams</h3><table><tr><th>Exam</th><th>Attendance</th><th>Score</th><th>Rank</th><th>Violations</th></tr>${d.exams.map((e) => `<tr class="click" data-href="#a-report/${e.id}"><td>${esc(e.title)}<div class="small muted">${fmt(e.start_ts)}</div></td><td>${e.status === 'upcoming' ? (e.registered ? 'Registered' : '—') : e.attended ? '<span class="att-P">Present</span>' : '<span class="att-A">Absent</span>'}</td><td>${e.attended ? `${e.score} / ${e.total}` : ''}</td><td>${e.rank || ''}</td><td class="${e.violations ? 'bad' : ''}">${e.violations || ''}</td></tr>`).join('') || '<tr><td colspan="5" class="muted">None</td></tr>'}</table></div>
   <div class="card"><h3>Hints used in practice</h3>${(d.hints || []).length ? `<table><tr><th>Problem</th><th>Hints opened</th><th>Solved</th><th>Last used</th></tr>${d.hints.map((x) => `<tr><td>${esc(x.title)}</td><td>${x.used}</td><td>${x.solved ? '<span class="ok">yes</span>' : '<span class="muted">not yet</span>'}</td><td class="small">${fmt(x.last)}</td></tr>`).join('')}</table>` : '<p class="small muted">No hints used — every practice solve was independent.</p>'}</div>
   <div class="card"><h3>Submissions</h3><div class="tscroll" style="max-height:420px"><table><tr><th>When</th><th>Problem</th><th>Where</th><th>Lang</th><th>Result</th><th></th></tr>${d.submissions.map((s) => `<tr><td class="small">${fmt(s.created)}</td><td>${esc(s.title)}</td><td class="small">${s.exam_id ? 'Exam' : 'Practice'}</td><td class="small">${esc(langName(s.lang))}</td><td class="v-${s.verdict}">${s.passed}/${s.total}</td><td><button class="sm" data-code="${s.id}">Code</button></td></tr>`).join('') || '<tr><td colspan="6" class="muted">None</td></tr>'}</table></div></div></div>`;
}
document.addEventListener('click', async (e) => {
  const b = e.target.closest('[data-code]'); if (!b) return;
  const s = await api('GET', '/api/admin/submissions/' + b.dataset.code);
  dialog(`<div class="row"><h3>${esc(s.name)} · ${esc(s.roll)}</h3><span class="sp"></span><button data-close>Close</button></div><p class="small muted">${esc(s.title)} · ${esc(langName(s.lang))} · <span class="v-${s.verdict}">${VNAME[s.verdict] || s.verdict}</span> ${s.passed}/${s.total} · ${fmt(s.created)}</p><pre class="io" style="max-height:60vh;background:var(--code);color:#e6edf7">${esc(s.code)}</pre>`);
});

/* ======================================================= ADMIN: question bank */
async function aBank() {
  const d = await api('GET', '/api/admin/problems');
  const f = JSON.parse(store.get('vcp:bf') || '{}');
  app.innerHTML = `<div class="head"><h2>Question bank</h2><div class="row"><a href="#a-ai"><button class="pri">✨ Generate with AI</button></a><a href="#a-problem/new"><button class="nv">Add question manually</button></a><button id="imp">Import JSON</button><button id="ej">Export JSON</button><button id="ec">Export CSV</button></div></div>
   <div class="card" id="packs" style="margin-bottom:12px;padding:12px 16px"><div class="row"><b>📦 Question packs</b><span class="small muted" id="pk-sum">loading…</span><span class="sp"></span><label class="btn sm" style="cursor:pointer"><input type="file" id="pk-file" accept=".json" hidden>Upload question pack (.json)</label></div><div id="pk-list" class="small" style="margin-top:6px"></div></div>
   <div class="row" style="margin-bottom:10px"><input id="q" placeholder="Search" value="${esc(f.q || '')}"><select id="t"><option value="">All topics</option>${CFG.topics.concat([...new Set(d.problems.map((p) => p.topic))].filter((t) => !CFG.topics.includes(t))).map((t) => `<option ${f.t === t ? 'selected' : ''}>${esc(t)}</option>`).join('')}</select>
   <select id="l"><option value="">All levels</option>${LV.map((l) => `<option ${f.l === l ? 'selected' : ''}>${l}</option>`).join('')}</select><select id="k"><option value="">All package levels</option>${Object.entries(CFG.tiers || {}).map(([k, v]) => `<option value="${k}">${esc(v)}</option>`).join('')}</select><select id="v"><option value="">Practice + exam-only</option><option value="1">In practice</option><option value="0">Exam-only (hidden)</option></select><span id="cnt" class="muted small"></span></div>
   <div class="tscroll"><table><thead><tr><th>ID</th><th>Title</th><th>Topic</th><th>Level</th><th>Marks</th><th>Tests (sample)</th><th>Practice</th><th>Students tried / solved</th><th></th></tr></thead><tbody id="tb"></tbody></table></div>
   <p class="small muted" style="margin-top:8px">Tip: mark questions you plan to use in an exam as <b>exam-only</b> so students cannot see them in practice beforehand.</p>`;
  const drawPacks = async () => {
    try {
      const pk = (await api('GET', '/api/admin/packs')).packs;
      const sch = pk.reduce((a, x) => a + (x.scheduled || 0), 0), nx = pk.filter((x) => x.next_date).sort((a, b) => a.next_date < b.next_date ? -1 : 1)[0];
      $('#pk-sum').textContent = pk.length ? `${pk.length} pack(s) installed` + (sch ? ` · ${sch} more question(s) will be added automatically — next ${nx.next_count} on ${new Date(nx.next_date + 'T00:00').toLocaleDateString(undefined, { weekday: 'short', day: 'numeric', month: 'short' })}` : ' · all questions released') : 'No packs installed yet.';
      $('#pk-list').innerHTML = pk.map((x) => `<div>${esc(x.file)}: ${x.released} of ${x.total} in the bank${x.scheduled ? ` · ${x.scheduled} scheduled` : ''}</div>`).join('');
    } catch (e) { $('#pk-sum').textContent = ''; }
  };
  drawPacks();
  $('#pk-file').onchange = async (e) => {
    const f = e.target.files[0]; if (!f) return;
    let items; try { items = JSON.parse(await f.text()); } catch (_) { return toast('This file is not valid JSON.', 1); }
    toast('Uploading ' + f.name + '…');
    try {
      let r; try { r = await api('POST', '/api/admin/packs/upload', { filename: f.name, problems: items }); }
      catch (err) { if (!/already installed/.test(err.message || '') || !confirm(f.name + ' is already installed. Replace it?')) throw err; r = await api('POST', '/api/admin/packs/upload', { filename: f.name, problems: items, replace: true }); }
      toast(`${r.added} new question(s) added` + (r.status && r.status.scheduled ? `, ${r.status.scheduled} scheduled for later` : '') + (r.skipped.length ? ` · ${r.skipped.length} skipped` : ''));
      setTimeout(() => location.reload(), 1200);
    } catch (err) { toast(err.message || 'Upload failed', 1); }
    e.target.value = '';
  };
  const draw = () => {
    const q = $('#q').value.toLowerCase(), t = $('#t').value, l = $('#l').value, v = $('#v').value, k = $('#k').value;
    store.set('vcp:bf', JSON.stringify({ q, t, l }));
    const L = d.problems.filter((p) => (!q || p.title.toLowerCase().includes(q) || (p.subtopic || '').toLowerCase().includes(q)) && (!t || p.topic === t) && (!l || p.difficulty === l) && (!k || p.tier === k) && (v === '' || String(p.practice) === v));
    $('#cnt').textContent = L.length + ' questions';
    $('#tb').innerHTML = L.map((p) => `<tr class="click" data-href="#a-problem/${p.id}"><td>${p.id}</td><td>${esc(p.title)}</td><td>${esc(p.topic)}</td><td>${pill(p.difficulty)}</td><td>${p.points}</td><td>${p.tests} (${p.samples})</td><td><label class="ck"><input type="checkbox" data-pr="${p.id}" ${p.practice ? 'checked' : ''}> ${p.practice ? 'Visible' : 'Exam-only'}</label></td><td>${p.users} / ${p.solved}</td><td><button class="sm" data-del="${p.id}">Delete</button></td></tr>`).join('');
  };
  ['#q', '#t', '#l', '#v', '#k'].forEach((s) => $(s).oninput = draw);
  $('#tb').onchange = async (e) => { const c = e.target.closest('[data-pr]'); if (!c) return; const full = await api('GET', '/api/admin/problems/' + c.dataset.pr); full.practice = c.checked ? 1 : 0; await api('PUT', '/api/admin/problems/' + c.dataset.pr, full); d.problems.find((p) => p.id == c.dataset.pr).practice = full.practice; draw(); toast('Saved'); };
  $('#tb').onclick = async (e) => { const b = e.target.closest('[data-del]'); if (!b) return; if (!b.dataset.sure) { b.dataset.sure = 1; b.textContent = 'Confirm'; b.classList.add('pri'); return; } try { await api('DELETE', '/api/admin/problems/' + b.dataset.del); d.problems = d.problems.filter((p) => p.id != b.dataset.del); draw(); toast('Deleted'); } catch (er) { toast(er.message, 1); } };
  $('#ej').onclick = () => dl('/api/admin/export/bank-json.csv'.replace('.csv', '.csv'));
  $('#ec').onclick = () => dl('/api/admin/export/problems.csv');
  $('#imp').onclick = () => dialog(`<h3>Import questions (JSON)</h3><p class="small muted">Paste a JSON array, for example one exported from another CodePrep server. Each item needs: title, topic, difficulty, statement, input_format, output_format, constraints, time_limit, points, tests: [{i, o, s}] (s = 1 for sample).</p><textarea id="js" rows="12" style="width:100%;font-family:Consolas,monospace"></textarea><input type="file" id="jf" accept=".json"><div class="row" style="margin-top:10px"><button class="pri" id="go">Import</button><button data-close>Cancel</button></div><p id="m" class="small"></p>`,
    (b) => { $('#jf', b).onchange = async () => { $('#js', b).value = await $('#jf', b).files[0].text(); };
      $('#go', b).onclick = async () => { try { const r = await api('POST', '/api/admin/problems/import', { problems: JSON.parse($('#js', b).value) }); $('#m', b).innerHTML = `<span class="ok">Imported ${r.imported}.</span> ${r.errors.map(esc).join('<br>')}`; if (!r.errors.length) setTimeout(() => { closeDialog(); route(); }, 1200); } catch (er) { $('#m', b).innerHTML = `<span class="bad">${esc(er.message)}</span>`; } }; });
  draw();
}

async function aProblem(id, sub) {
  let draftId = null;
  const p = id === 'new' && sub && sub.startsWith('d') ? await api('GET', '/api/admin/ai/drafts/' + (draftId = sub.slice(1))).then((d) => d.data) : id === 'new' ? { title: '', topic: CFG.topics[0], difficulty: 'Easy', statement: '', input_format: '', output_format: '', constraints: '', time_limit: 2, points: 10, practice: 1, tests: [{ i: '', o: '', s: 1 }, { i: '', o: '', s: 0 }, { i: '', o: '', s: 0 }] } : await api('GET', '/api/admin/problems/' + id);
  app.innerHTML = `<div class="head"><h2>${id === 'new' ? 'Add a question' : 'Edit question #' + id}</h2><a href="#a-bank"><button>Back to bank</button></a></div>
  <form id="f" class="grid g2" novalidate><div class="card grid" style="gap:10px">
    <label class="f">Title<input name="title" value="${esc(p.title)}" required></label>
    <div class="grid g3" style="gap:10px"><label class="f">Topic<select name="topic">${[...new Set([...CFG.topics, p.topic])].map((t) => `<option ${t === p.topic ? 'selected' : ''}>${esc(t)}</option>`).join('')}</select></label>
     <label class="f">Level<select name="difficulty">${LV.map((l) => `<option ${l === p.difficulty ? 'selected' : ''}>${l}</option>`).join('')}</select></label>
     <label class="f">Marks<input name="points" type="number" min="1" value="${p.points}"></label><label class="f">Time limit (s, C/C++)<input name="time_limit" type="number" step="0.5" min="0.5" max="10" value="${p.time_limit}"></label></div>
    <label class="f">Problem statement<textarea name="statement" rows="7" required>${esc(p.statement)}</textarea></label>
    <label class="f">Input format<textarea name="input_format" rows="2">${esc(p.input_format)}</textarea></label>
    <label class="f">Output format<textarea name="output_format" rows="2">${esc(p.output_format)}</textarea></label>
    <label class="f">Constraints<input name="constraints" value="${esc(p.constraints)}"></label>
    <label class="ck"><input type="checkbox" name="practice" ${p.practice ? 'checked' : ''}> Visible in practice (untick for exam-only questions)</label>
    <div class="grid" style="gap:6px"><div class="small muted" style="font-weight:600">Hints for practice (shown one at a time, never in exams)</div>${[0, 1, 2].map((i) => `<input class="hint" placeholder="Hint ${i + 1}" value="${esc((p.meta?.hints || [])[i] || '')}">`).join('')}</div>
    <label class="f">Approach / editorial note (trainer only)<textarea name="approach" rows="3">${esc(p.meta?.approach || '')}</textarea></label>
    ${draftId ? '<div class="notice">AI draft — check the statement, constraints and tests, then save.</div>' : ''}
    <p class="small muted">Java gets 2× + 1s and Python 3× the time limit automatically.</p></div>
   <div class="card"><h3>Test cases</h3><p class="small muted">Sample tests are shown to students. Hidden tests are used for scoring and are never shown. Add edge cases (smallest input, largest input, negative numbers, duplicates) as hidden tests.</p>
    <div id="tests"></div><button type="button" id="add">+ Add test case</button>
    <details style="margin-top:12px" open><summary><b>Fill expected outputs from a reference solution</b></summary><p class="small muted">Write a correct solution; it will be run on every input above to fill the expected outputs.</p>
     <div class="row"><select id="rl">${CFG.languages.map((l) => `<option value="${l.id}">${esc(l.name)}</option>`).join('')}</select><button type="button" class="nv" id="gen">Generate outputs</button><span id="gm" class="small"></span></div>
     <div class="editor" id="red" style="height:260px;margin-top:8px;border-radius:10px"></div></details>
    <div class="row" style="margin-top:14px"><button class="pri">Save question</button><span id="msg" class="small"></span></div></div></form>`;
  const row = (t) => { const d = document.createElement('div'); d.className = 'tcrow'; d.innerHTML = `<label class="f">Input<textarea class="ti">${esc(t.i)}</textarea></label><label class="f">Expected output<textarea class="to">${esc(t.o)}</textarea></label><div class="grid" style="gap:6px;align-content:start"><label class="ck small"><input type="checkbox" class="ts" ${t.s ? 'checked' : ''}>Sample</label><button type="button" class="sm" data-rm>Remove</button></div>`; $('#tests').append(d); };
  p.tests.forEach(row);
  $('#add').onclick = () => row({ i: '', o: '', s: 0 });
  $('#tests').onclick = (e) => { if (e.target.closest('[data-rm]')) e.target.closest('.tcrow').remove(); };
  const red = Editor($('#red'), {}); red.set(p.meta?.solutions?.python || CFG.starters.python); $('#rl').value = 'python';
  $('#rl').onchange = () => red.set(CFG.starters[$('#rl').value]);
  $('#gen').onclick = async () => {
    const rows = $$('.tcrow'); $('#gm').textContent = 'Running…'; $('#gm').className = 'small';
    try { const r = await api('POST', '/api/admin/generate-outputs', { lang: $('#rl').value, code: red.get(), inputs: rows.map((x) => $('.ti', x).value), time_limit: +$('[name=time_limit]').value });
      if (r.error) { $('#gm').textContent = r.error; $('#gm').className = 'small bad'; return; }
      r.outputs.forEach((o, i) => $('.to', rows[i]).value = o); $('#gm').textContent = `Filled ${r.outputs.length} outputs.`; $('#gm').className = 'small ok';
    } catch (er) { $('#gm').textContent = er.message; $('#gm').className = 'small bad'; }
  };
  $('#f').onsubmit = async (e) => {
    e.preventDefault(); const fd = new FormData(e.target);
    const body = { ...Object.fromEntries(fd), meta: { hints: $$('.hint').map((x) => x.value.trim()).filter(Boolean), approach: fd.get('approach') || '', solutions: { ...(p.meta?.solutions || {}), ...(red.get().trim() && red.get() !== CFG.starters[$('#rl').value] ? { [$('#rl').value]: red.get() } : {}) }, ...(p.meta?.source ? { source: p.meta.source } : {}) }, practice: fd.get('practice') ? 1 : 0, points: +fd.get('points'), time_limit: +fd.get('time_limit'),
      tests: $$('.tcrow').map((x) => ({ i: $('.ti', x).value, o: $('.to', x).value, s: $('.ts', x).checked ? 1 : 0 })).filter((t) => t.i.trim() || t.o.trim()) };
    try { const r = id === 'new' ? await api('POST', '/api/admin/problems', body) : await api('PUT', '/api/admin/problems/' + id, body); if (draftId) await api('POST', `/api/admin/ai/drafts/${draftId}/saved`, { problem_id: r.id }); toast('Question saved'); location.hash = 'a-problem/' + r.id; }
    catch (er) { $('#msg').textContent = er.message; $('#msg').className = 'small bad'; }
  };
}

/* ======================================================= ADMIN: AI question generator */
const AI_EXAMPLES = [
  { label: 'Infosys SP/DSE style, 5 DP problems', v: { tier: 'service-advanced', company: 'Infosys Specialist Programmer / Digital Specialist Engineer', topic: 'Dynamic Programming', difficulty: 'Hard', count: 5, prompt: 'Story-based dynamic programming problems with constraints up to 10^5 where a brute force must time out.' } },
  { label: 'Mass-recruiter round, 5 easy array/string problems', v: { tier: 'service-basic', company: 'TCS NQT / Wipro / Cognizant / Accenture standard role', topic: 'Arrays', difficulty: 'Easy', count: 5, prompt: 'Simple array and string manipulation problems like typical first questions in a service-company coding round.' } },
  { label: 'Sliding window, medium, 3 problems', v: { tier: 'service-advanced', concept: 'Sliding window (fixed and variable size)', topic: 'Arrays', difficulty: 'Medium', count: 3 } },
  { label: 'Power Programmer / product level graphs', v: { tier: 'premium', company: 'Infosys Power Programmer / product company', topic: 'Graphs', difficulty: 'Hard', count: 3, prompt: 'Shortest path or DSU based problems on graphs with up to 2*10^5 nodes.' } },
  { label: 'Exact title: "Minimum platforms needed"', v: { tier: 'service-advanced', concept: 'Minimum number of railway platforms needed (sort + sweep)', topic: 'Greedy', difficulty: 'Medium', count: 1 } },
];
async function aAI() {
  const st = await api('GET', '/api/admin/ai/jobs');
  const saved = JSON.parse(store.get('vcp:aiform') || '{}');
  const v = (k, d) => esc(saved[k] ?? d);
  app.innerHTML = `<div class="head"><div><h2>✨ AI question generator</h2><p class="muted">Describe the questions you need. The AI writes the problem, the edge cases, a random large-test generator and two reference solutions (Python and C++). CodePrep then <b>runs both solutions in its own judge</b> to compute the expected outputs and checks that they agree. You review every question before it goes into the bank.</p></div><a href="#a-bank"><button>Back to bank</button></a></div>
  ${st.configured ? '' : '<div class="notice" style="margin-bottom:12px">The AI provider is not set up yet. Go to <a href="#a-settings">Settings → AI question generator</a> and add your API key (Claude, OpenAI, or a free local model via Ollama).</div>'}
  <div class="grid g2" style="align-items:start"><form class="card grid" id="f" style="gap:10px">
    <h3>What do you need?</h3>
    <div class="chips">${AI_EXAMPLES.map((x, i) => `<label style="cursor:pointer" data-ex="${i}">${esc(x.label)}</label>`).join('')}</div>
    <label class="f">Request in your own words (optional)<textarea name="prompt" rows="3" placeholder="e.g. 4 medium problems on prefix sums for Infosys SP, story about shops and customers">${v('prompt', '')}</textarea></label>
    <div class="grid g3" style="gap:10px">
     <label class="f">Hiring level (salary band)<select name="tier"><option value="service-basic">Service companies · standard roles (≈3–4.5 LPA)</option><option value="service-advanced">Service · specialist / digital roles (≈5–9 LPA)</option><option value="premium">Premium / product roles (10+ LPA)</option><option value="">No preset — use my request only</option></select></label>
     <label class="f">Company / role to model (optional)<input name="company" value="${v('company', '')}" placeholder="e.g. Infosys Specialist Programmer"></label>
     <label class="f">Topic<select name="topic"><option value="">Any</option>${CFG.topics.map((t) => `<option ${saved.topic === t ? 'selected' : ''}>${esc(t)}</option>`).join('')}</select></label>
     <label class="f">Concept or exact title (optional)<input name="concept" value="${v('concept', '')}" placeholder="e.g. Longest subarray with sum K"></label>
     <label class="f">Difficulty<select name="difficulty">${['Any', ...LV].map((l) => `<option ${saved.difficulty === l ? 'selected' : ''}>${l}</option>`).join('')}</select></label>
     <label class="f">How many questions (1–10)<input name="count" type="number" min="1" max="10" value="${v('count', 3)}"></label>
     <label class="f">Hidden test cases per question<input name="hidden_tests" type="number" min="4" max="20" value="${v('hidden_tests', 8)}"></label>
     <label class="f">…of which large random tests<input name="large_tests" type="number" min="0" max="5" value="${v('large_tests', 3)}"></label>
     <label class="f">Time limit (seconds, C/C++)<input name="time_limit" type="number" min="1" max="5" step="0.5" value="${v('time_limit', 2)}"></label></div>
    <label class="f">Extra instructions (optional)<input name="extra" value="${v('extra', '')}" placeholder="e.g. avoid floating point; use Indian names and rupees in stories"></label>
    <label class="ck"><input type="checkbox" name="exam_only" ${saved.exam_only === false ? '' : 'checked'}> Save as <b>exam-only</b> (hidden from practice) by default</label>
    <div class="row"><button class="pri" ${st.configured ? '' : 'disabled'}>Generate questions</button><span id="msg" class="small"></span></div>
    <p class="small muted">Each question takes roughly 30–90 seconds (AI writing plus judge verification). You can leave this page; drafts stay here.</p></form>
   <div class="grid" style="gap:14px"><div class="card"><h3>Generation jobs</h3><div id="jobs"></div></div></div></div>
  <div class="card" style="margin-top:14px"><h3>Drafts waiting for your review</h3><div id="drafts"></div></div>`;
  if (saved.tier !== undefined) $('[name=tier]').value = saved.tier;
  $$('[data-ex]').forEach((c) => c.onclick = () => { const x = AI_EXAMPLES[c.dataset.ex].v; for (const [k, val] of Object.entries(x)) { const el = $(`[name=${k}]`); if (el) el.value = val; } ['prompt', 'concept', 'company'].forEach((k) => { if (!(k in x)) $(`[name=${k}]`).value = ''; }); });
  const draw = (d) => {
    $('#jobs').innerHTML = d.jobs.length ? `<table>${d.jobs.map((j) => `<tr><td><b>#${j.id}</b> ${esc(j.params.prompt || j.params.concept || j.params.topic || '')}<div class="small muted">${esc(j.params.tier || '')} ${esc(j.params.company || '')} · ${fmt(j.created)}</div>
      <details><summary class="small">log</summary><pre class="io" style="max-height:160px">${esc(j.log)}</pre></details></td><td class="${j.status === 'done' ? 'ok' : j.status === 'running' || j.status === 'queued' ? 'warn' : 'muted'}">${j.status}<div class="small">${j.done}/${j.total}</div></td>
      <td>${j.status === 'running' || j.status === 'queued' ? `<button class="sm" data-cancel="${j.id}">Stop</button>` : ''}</td></tr>`).join('')}</table>` : '<p class="muted">No jobs yet.</p>';
    const nd = d.drafts.filter((x) => x.status === 'new');
    $('#drafts').innerHTML = nd.length ? `<table><tr><th>Question</th><th>Topic</th><th>Level</th><th>Tests</th><th>Check</th><th></th></tr>${nd.map((x) => `<tr><td><b>${esc(x.title)}</b><div class="small muted">job #${x.job_id}</div></td><td>${esc(x.topic)}</td><td>${pill(x.difficulty)}</td><td>${x.samples} sample + ${x.tests - x.samples} hidden</td>
      <td>${x.verified ? '<span class="ok">✓ Verified</span><div class="small muted">Python and C++ agree</div>' : '<span class="warn">⚠ Review carefully</span>'}</td>
      <td class="row" style="gap:4px"><button class="sm nv" data-prev="${x.id}">Preview</button><a href="#a-problem/new/d${x.id}"><button class="sm">Edit &amp; save</button></a><button class="sm pri" data-ok="${x.id}">Add to bank</button><button class="sm" data-no="${x.id}">Discard</button></td></tr>`).join('')}</table>` : '<p class="muted">No drafts waiting. Generated questions appear here for review.</p>';
  };
  draw(st);
  if (st.jobs.some((j) => j.status === 'running' || j.status === 'queued')) timers.push(setInterval(async () => { const d = await api('GET', '/api/admin/ai/jobs'); draw(d); if (!d.jobs.some((j) => j.status === 'running' || j.status === 'queued')) clearTimers(); }, 4000));
  $('#f').onsubmit = async (e) => {
    e.preventDefault(); const fd = new FormData(e.target);
    const body = { ...Object.fromEntries(fd), exam_only: !!fd.get('exam_only'), count: +fd.get('count'), hidden_tests: +fd.get('hidden_tests'), large_tests: +fd.get('large_tests'), time_limit: +fd.get('time_limit') };
    store.set('vcp:aiform', JSON.stringify(body));
    try { await api('POST', '/api/admin/ai/generate', body); toast('Generation started'); aAI(); } catch (er) { $('#msg').textContent = er.message; $('#msg').className = 'small bad'; }
  };
  app.onclick = async (e) => {
    const c = e.target.closest('[data-cancel]'), pv = e.target.closest('[data-prev]'), ok = e.target.closest('[data-ok]'), no = e.target.closest('[data-no]');
    if (c) { await api('POST', `/api/admin/ai/jobs/${c.dataset.cancel}/cancel`); toast('Stopping after the current question'); }
    if (no) { await api('POST', `/api/admin/ai/drafts/${no.dataset.no}/discard`); draw(await api('GET', '/api/admin/ai/jobs')); }
    if (ok) { const pr = confirmPractice(); const r = await api('POST', `/api/admin/ai/drafts/${ok.dataset.ok}/approve`, pr); toast('Added to the question bank (#' + r.problem_id + ')'); draw(await api('GET', '/api/admin/ai/jobs')); }
    if (pv) {
      const d = await api('GET', '/api/admin/ai/drafts/' + pv.dataset.prev); const p = d.data;
      const pp = { ...p, samples: p.tests.filter((t) => t.s), test_count: p.tests.length, marks: p.points };
      dialog(`<div class="row"><span class="sp"></span><button data-close>Close</button></div>${statementHTML(pp)}
        <h4>Verification report</h4><pre class="io">${esc(d.report)}</pre>
        <h4>Hidden tests (${p.tests.filter((t) => !t.s).length})</h4>${p.tests.filter((t) => !t.s).slice(0, 6).map((t, i) => `<div class="samp"><div class="small muted">Input ${i + 1}<pre class="io">${esc(t.i.length > 600 ? t.i.slice(0, 600) + ' …(large)' : t.i)}</pre></div><div class="small muted">Expected<pre class="io">${esc(t.o.length > 300 ? t.o.slice(0, 300) + ' …' : t.o)}</pre></div></div>`).join('')}
        <h4>Hints for practice</h4><ol>${(p.meta.hints || []).map((h) => `<li>${esc(h)}</li>`).join('')}</ol><h4>Approach</h4><p>${esc(p.meta.approach || '')}</p>
        <details><summary><b>Reference solutions</b></summary><pre class="io">${esc(p.meta.solutions?.cpp || '')}</pre><pre class="io">${esc(p.meta.solutions?.python || '')}</pre></details>`);
    }
  };
  function confirmPractice() { return { practice: !$('[name=exam_only]').checked }; }
}

/* ======================================================= ADMIN: exams */
async function aExams() {
  const d = await api('GET', '/api/admin/exams');
  app.innerHTML = `<div class="head"><h2>Exams</h2><a href="#a-exam/new"><button class="pri">Schedule a new exam</button></a></div>
   <div class="tscroll"><table><thead><tr><th>Exam</th><th>Status</th><th>Start</th><th>Duration</th><th>Branches</th><th>Questions</th><th>Registered</th><th>Attended</th><th></th></tr></thead><tbody>
   ${d.exams.map((e) => `<tr><td><b>${esc(e.title)}</b></td><td>${stpill(e.status)}</td><td>${fmt(e.start_ts)}</td><td>${e.duration_min} min</td><td>${esc(e.branches || 'All')}</td><td>${e.problems.length}</td><td>${e.registered}</td><td>${e.attended}</td>
    <td class="row" style="gap:4px;flex-wrap:nowrap"><a href="#a-report/${e.id}"><button class="sm nv">${e.status === 'live' ? 'Live monitor' : 'Results'}</button></a><a href="#a-exam/${e.id}"><button class="sm">Edit</button></a><button class="sm" data-dup="${e.id}">Duplicate</button><button class="sm" data-del="${e.id}">Delete</button></td></tr>`).join('') || '<tr><td colspan="9" class="muted">No exams yet.</td></tr>'}</tbody></table></div>`;
  app.onclick = async (e) => {
    const del = e.target.closest('[data-del]'), dup = e.target.closest('[data-dup]');
    if (del) { if (!del.dataset.sure) { del.dataset.sure = 1; del.textContent = 'Confirm delete'; del.classList.add('pri'); return; } await api('DELETE', '/api/admin/exams/' + del.dataset.del); toast('Exam deleted'); route(); }
    if (dup) { const x = d.exams.find((y) => y.id == dup.dataset.dup); await api('POST', '/api/admin/exams', { ...x, title: x.title + ' (copy)', start_ts: Date.now() / 1000 + 86400, reg_deadline: null }); toast('Copy created for tomorrow — edit its time'); route(); }
  };
}

async function aExam(id) {
  app.onclick = null;
  const [bank, st, ex] = await Promise.all([api('GET', '/api/admin/problems'), api('GET', '/api/admin/students'), id === 'new' ? null : api('GET', '/api/admin/exams')]);
  const e = id === 'new' ? { title: '', description: '', start_ts: Math.ceil(Date.now() / 1000 / 900) * 900 + 3600, duration_min: 60, branches: '', require_reg: 1, reg_deadline: null, problems: [], settings: { max_violations: 4, mode: 'lab', webcam: false, snap_interval: 30, face_check: true, single_screen: false, noise: false, fullscreen: true, block_copy: true, show_results: 'tests', shuffle: true, allow_resume: true, late_entry_min: 15, languages: ['c', 'cpp', 'java', 'python'] } } : ex.exams.find((x) => x.id == id);
  const s = e.settings; const sel = new Map(e.problems.map((x) => [x.id, x.marks]));
  const brs = [...new Set(['CSE', 'CSM', 'CAI', 'CSD', 'CSC', 'IT', 'ECE', 'EEE', ...st.branches.filter(Boolean)])];
  const ebr = (e.branches || '').split(',').map((x) => x.trim()).filter(Boolean);
  app.innerHTML = `<div class="head"><h2>${id === 'new' ? 'Schedule an exam' : 'Edit exam'}</h2><a href="#a-exams"><button>Back</button></a></div>
  <form id="f" class="grid g2" novalidate><div class="grid" style="gap:14px;align-content:start">
   <div class="card grid" style="gap:10px"><h3>Details</h3><label class="f">Exam title<input name="title" value="${esc(e.title)}" placeholder="e.g. Infosys SE Coding Mock 1" required></label>
    <label class="f">Instructions for students (optional)<textarea name="description" rows="2">${esc(e.description || '')}</textarea></label>
    <div class="grid g3" style="gap:10px"><label class="f">Start date & time<input name="start" type="datetime-local" value="${toLocalInput(e.start_ts)}"></label><label class="f">Duration (minutes)<input name="duration_min" type="number" min="5" max="600" value="${e.duration_min}"></label>
     <label class="f">Late entry allowed (minutes)<input name="late" type="number" min="0" max="600" value="${s.late_entry_min}"></label></div>
    <div><div class="small muted" style="font-weight:600;margin-bottom:4px">Branches (none ticked = open to all)</div><div class="chips">${brs.map((b) => `<label><input type="checkbox" name="br" value="${esc(b)}" ${ebr.includes(b) ? 'checked' : ''}>${esc(b)}</label>`).join('')}</div></div>
    <label class="ck"><input type="checkbox" name="require_reg" ${e.require_reg ? 'checked' : ''}> Students must register in advance</label>
    <label class="f">Registration closes at (optional)<input name="reg_deadline" type="datetime-local" value="${e.reg_deadline ? toLocalInput(e.reg_deadline) : ''}"></label></div>
   <div class="card grid" style="gap:10px"><h3>Strict proctoring</h3>
    <label class="f">Where will students take this exam?<select name="mode"><option value="lab" ${s.mode !== 'remote' ? 'selected' : ''}>In the college lab (invigilated)</option><option value="remote" ${s.mode === 'remote' ? 'selected' : ''}>From home on their own laptops (remote proctoring)</option></select></label>
    <div id="rmt" class="card" style="background:#f6f8fc;padding:10px 12px;${s.mode === 'remote' ? '' : 'display:none'}"><b class="small">Remote proctoring</b>
     <label class="ck"><input type="checkbox" name="cam" ${s.webcam || s.mode === 'remote' ? 'checked' : ''}> Webcam required: identity photo before start, photos during the exam and at every violation</label>
     <div class="row"><label class="f">Photo every (seconds)<input name="snap" type="number" min="10" max="300" value="${s.snap_interval || 30}" style="width:110px"></label></div>
     <label class="ck"><input type="checkbox" name="face" ${s.face_check !== false ? 'checked' : ''}> Warn when no face or more than one face is visible (on browsers that support face detection)</label>
     <label class="ck"><input type="checkbox" name="ss" ${s.single_screen ? 'checked' : ''}> Block extra monitors (single screen only)</label>
     <label class="ck"><input type="checkbox" name="noise" ${s.noise ? 'checked' : ''}> Log sustained talking or noise (microphone; logged for review, not counted)</label>
     <p class="small muted">Webcam proctoring needs the site to be opened over HTTPS (see the setup guide, section 9).</p></div>
    <div class="grid g3" style="gap:10px"><label class="f">Warnings before termination<input name="warns" type="number" min="0" max="19" value="${Math.max(0, s.max_violations - 1)}"></label>
     <label class="f">Show results to students<select name="show"><option value="tests" ${s.show_results === 'tests' ? 'selected' : ''}>Immediately (test cases passed)</option><option value="after" ${s.show_results === 'after' ? 'selected' : ''}>Only after the exam ends</option></select></label></div>
    <label class="ck"><input type="checkbox" name="fs" ${s.fullscreen ? 'checked' : ''}> Require full screen (leaving it counts as a violation)</label>
    <label class="ck"><input type="checkbox" name="bc" ${s.block_copy ? 'checked' : ''}> Block copy, paste, cut, drag-and-drop and right-click</label>
    <label class="ck"><input type="checkbox" name="sh" ${s.shuffle ? 'checked' : ''}> Shuffle question order for each student</label>
    <label class="ck"><input type="checkbox" name="ar" ${s.allow_resume ? 'checked' : ''}> Allow re-entry after a power or network failure (each re-entry counts as a violation)</label>
    <div><div class="small muted" style="font-weight:600;margin-bottom:4px">Allowed languages</div><div class="chips">${CFG.languages.map((l) => `<label><input type="checkbox" name="lang" value="${l.id}" ${s.languages.includes(l.id) ? 'checked' : ''}>${esc(l.name)}</label>`).join('')}</div></div>
    <p class="small muted">After the warnings are used up, the next violation terminates the exam and the student sees a <b>malpractice report</b>. Minimising the window, tab switches, window changes, leaving full screen, copy-paste attempts, developer-tools keys, sudden large code insertions, a second login and network address changes are all recorded with timestamps.</p></div>
   <div class="row"><button class="pri">${id === 'new' ? 'Schedule exam' : 'Save changes'}</button><span id="msg" class="small"></span></div></div>
   <div class="card"><h3>Questions <span class="muted small" id="sc"></span></h3>
    <div class="row" style="margin-bottom:8px"><input id="q" placeholder="Search"><select id="t"><option value="">All topics</option>${[...new Set(bank.problems.map((p) => p.topic))].sort().map((t) => `<option>${esc(t)}</option>`).join('')}</select><select id="l"><option value="">All levels</option>${LV.map((l) => `<option>${l}</option>`).join('')}</select><select id="k"><option value="">All package levels</option>${Object.entries(CFG.tiers || {}).map(([k, v]) => `<option value="${k}">${esc(v)}</option>`).join('')}</select></div>
    <div class="row small" style="margin-bottom:8px">Random pick: <input id="rn" type="number" min="1" value="1" style="width:60px"> from current filter <button type="button" class="sm" id="rp">Add random</button><button type="button" class="sm" id="clr">Clear selection</button></div>
    <div class="tscroll" style="max-height:62vh"><table><thead><tr><th></th><th>Question</th><th>Topic</th><th>Level</th><th>Marks</th><th>Practice</th></tr></thead><tbody id="tb"></tbody></table></div>
    <p class="small muted">Questions visible in practice may already have been solved by students. For fair exams, use exam-only questions (untick "Visible in practice" in the question bank).</p></div></form>`;
  const draw = () => {
    const q = $('#q').value.toLowerCase(), t = $('#t').value, l = $('#l').value, k = $('#k').value;
    const L = bank.problems.filter((p) => (!q || p.title.toLowerCase().includes(q) || (p.subtopic || '').toLowerCase().includes(q)) && (!t || p.topic === t) && (!l || p.difficulty === l) && (!k || p.tier === k)).sort((a, b) => (sel.has(b.id) - sel.has(a.id)) || a.id - b.id);
    $('#tb').innerHTML = L.map((p) => `<tr><td><input type="checkbox" data-p="${p.id}" ${sel.has(p.id) ? 'checked' : ''}></td><td>${esc(p.title)}</td><td class="small">${esc(p.topic)}</td><td>${pill(p.difficulty)}</td><td><input type="number" data-m="${p.id}" value="${sel.get(p.id) ?? p.points}" min="1" style="width:70px" ${sel.has(p.id) ? '' : 'disabled'}></td><td class="small">${p.practice ? 'visible' : '<b>exam-only</b>'}</td></tr>`).join('');
    const tot = [...sel.values()].reduce((a, b) => a + +b, 0); $('#sc').textContent = `· ${sel.size} selected · ${tot} marks`;
    return L;
  };
  $('[name=mode]').onchange = () => { $('#rmt').style.display = $('[name=mode]').value === 'remote' ? '' : 'none'; };
  ['#q', '#t', '#l', '#k'].forEach((x) => $(x).oninput = draw);
  $('#tb').onchange = (ev) => { const c = ev.target.closest('[data-p]'), m = ev.target.closest('[data-m]'); if (c) { const p = bank.problems.find((x) => x.id == c.dataset.p); c.checked ? sel.set(p.id, p.points) : sel.delete(p.id); draw(); } if (m) { sel.set(+m.dataset.m, +m.value); draw(); } };
  $('#rp').onclick = () => { const L = draw().filter((p) => !sel.has(p.id)); for (let i = 0; i < +$('#rn').value && L.length; i++) { const p = L.splice(Math.floor(Math.random() * L.length), 1)[0]; sel.set(p.id, p.points); } draw(); };
  $('#clr').onclick = () => { sel.clear(); draw(); };
  draw();
  $('#f').onsubmit = async (ev) => {
    ev.preventDefault(); const fd = new FormData(ev.target);
    const body = { title: fd.get('title'), description: fd.get('description'), start_ts: new Date(fd.get('start')).getTime() / 1000, duration_min: +fd.get('duration_min'), branches: fd.getAll('br').join(','), require_reg: !!fd.get('require_reg'),
      reg_deadline: fd.get('reg_deadline') ? new Date(fd.get('reg_deadline')).getTime() / 1000 : null, problems: [...sel].map(([id_, marks]) => ({ id: id_, marks })),
      settings: { max_violations: +fd.get('warns') + 1, mode: fd.get('mode'), webcam: fd.get('mode') === 'remote' && !!fd.get('cam'), snap_interval: +fd.get('snap') || 30, face_check: !!fd.get('face'), single_screen: !!fd.get('ss'), noise: !!fd.get('noise'), show_results: fd.get('show'), fullscreen: !!fd.get('fs'), block_copy: !!fd.get('bc'), shuffle: !!fd.get('sh'), allow_resume: !!fd.get('ar'), late_entry_min: +fd.get('late'), languages: fd.getAll('lang') } };
    if (!body.start_ts) { $('#msg').textContent = 'Choose the start date and time.'; $('#msg').className = 'small bad'; return; }
    try { if (id === 'new') await api('POST', '/api/admin/exams', body); else await api('PUT', '/api/admin/exams/' + id, body); toast('Exam saved'); location.hash = 'a-exams'; }
    catch (er) { $('#msg').textContent = er.message; $('#msg').className = 'small bad'; }
  };
}

/* ======================================================= ADMIN: exam report */
async function aReport(id, tab = 'results') {
  app.onclick = null;
  const d = await api('GET', `/api/admin/exams/${id}/report`); const E = d.exam, S = d.summary;
  app.innerHTML = `<div class="head"><div><h2>${esc(E.title)}</h2><p class="muted">${stpill(E.status)} ${fmt(E.start_ts)} – ${fmt(E.end_ts)} · ${esc(E.branches || 'All branches')} · ${d.questions.length} questions · ${d.total_marks} marks · terminates after ${Math.max(0, E.settings.max_violations - 1)} warning(s)${E.settings.mode === 'remote' || E.settings.webcam ? ' · <b>remote, webcam</b>' : ''}</p></div>
   <div class="row"><button data-x="results">Results CSV</button><button data-x="violations">Violations CSV</button><a href="#a-exam/${id}"><button>Edit exam</button></a></div></div>
   <div class="tiles"><div class="tile"><span>Registered</span><b>${S.registered}</b></div><div class="tile o"><span>Attended</span><b>${S.attended}</b><span>${S.registered ? Math.round(100 * S.attended / S.registered) : 0}% attendance</span></div><div class="tile r"><span>Absent</span><b>${S.absent}</b></div>
    <div class="tile g"><span>Average score</span><b>${S.avg}</b><span>highest ${S.max} / ${d.total_marks}</span></div><div class="tile r"><span>Flagged for violations</span><b>${S.flagged}</b></div>${E.status === 'live' ? `<div class="tile o"><span>Online now</span><b>${S.online}</b></div>` : ''}</div>
   <div class="tabs">${[['results', 'Results & ranking'], ['live', 'Live monitor'], ['violations', 'Violation log'], ['similarity', 'Code similarity'], ['malpractice', 'Malpractice & proctoring'], ['shortlist', 'Shortlist'], ['attendance', 'Attendance']].map(([k, l]) => `<button data-tab="${k}" class="${k === tab ? 'on' : ''}">${l}</button>`).join('')}</div><div id="tc"></div>`;
  $$('[data-x]').forEach((b) => b.onclick = () => dl(`/api/admin/export/${b.dataset.x}.csv?exam=${id}`));
  $$('[data-tab]').forEach((b) => b.onclick = () => { location.hash = `a-report/${id}/${b.dataset.tab}`; });
  const tc = $('#tc');
  const actions = (r) => r.status === 'Absent' ? (r.registered ? '' : `<button class="sm" data-act="register" data-u="${r.user_id}">Register</button>`) : `${r.finished ? `<button class="sm" data-act="reopen" data-u="${r.user_id}" title="Let the student continue">Re-open</button>` : `<button class="sm" data-act="end" data-u="${r.user_id}">End now</button>`}<button class="sm" data-act="fresh" data-u="${r.user_id}" title="Delete all submissions and let the student start again">Reset</button>`;
  tc.onclick = async (ev) => { const b = ev.target.closest('[data-act]'); if (!b) return; if (b.dataset.act !== 'reopen' && b.dataset.act !== 'register' && !b.dataset.sure) { b.dataset.sure = 1; b.textContent = 'Confirm'; b.classList.add('pri'); return; } await api('POST', `/api/admin/exams/${id}/reset/${b.dataset.u}`, { mode: b.dataset.act }); toast('Done'); aReport(id, tab); };
  if (tab === 'results') {
    tc.innerHTML = `<div class="tscroll"><table><thead><tr><th>Rank</th><th>Roll</th><th>Name</th><th>Branch</th><th>Status</th><th>Score</th><th>%</th>${d.questions.map((q, i) => `<th title="${esc(q.title)}">Q${i + 1} (${q.marks})</th>`).join('')}<th>Violations</th><th>Ended by</th><th>Time to last gain</th><th></th></tr></thead><tbody>
     ${d.rows.map((r) => `<tr><td><b>${r.rank || ''}</b></td><td>${esc(r.roll)}</td><td><a href="#a-student/${r.user_id}">${esc(r.name)}</a></td><td>${esc(r.branch)}</td><td class="${r.status === 'Absent' ? 'att-A' : r.status === 'Finished' ? 'att-P' : 'warn'}">${r.status}</td><td><b>${r.score}</b></td><td>${r.percent}</td>
      ${r.per.map((p) => `<td>${p.sub_id ? `<button class="link" data-code="${p.sub_id}">${p.score}</button><div class="small muted">${p.passed}/${p.total} · ${esc(p.lang)}</div>` : '<span class="muted">—</span>'}</td>`).join('')}
      <td class="${r.violations ? 'bad' : ''}">${r.violations}</td><td class="small ${r.finish_reason === 'violations' ? 'bad' : ''}">${esc(r.finish_reason || '')}</td><td class="small">${r.time_used_min != null ? r.time_used_min + ' min' : ''}</td><td class="row" style="gap:4px;flex-wrap:nowrap">${actions(r)}</td></tr>`).join('') || `<tr><td colspan="${10 + d.questions.length}" class="muted">No students registered yet.</td></tr>`}</tbody></table></div>
     <p class="small muted">Ranking: higher score first; ties broken by less time to reach the final score, then fewer violations. Click a score to see the code.</p>
     <div class="card" style="margin-top:12px"><h3>Question-wise performance</h3>${d.questions.map((q, i) => { const att = d.rows.filter((r) => r.per[i].sub_id); const full = att.filter((r) => r.per[i].score >= q.marks); return `<div class="hrow"><span>Q${i + 1}. ${esc(q.title)}</span>${bar(full.length, S.attended || 1)}<span>${full.length}/${S.attended}</span></div>`; }).join('')}<p class="small muted">Bars show students with full marks out of those who attended.</p></div>`;
  }
  if (tab === 'live') {
    const draw = (dd) => {
      tc.innerHTML = `<p class="small muted">Refreshes every 10 seconds. Online = page open and sending a heartbeat in the last minute.</p><div class="tscroll"><table><thead><tr><th>Roll</th><th>Name</th><th>Branch</th><th>State</th><th>Online</th><th>Score</th><th>Submissions</th><th>Violations</th><th></th></tr></thead><tbody>
      ${dd.rows.sort((a, b) => b.violations - a.violations || b.score - a.score).map((r) => `<tr><td>${esc(r.roll)}</td><td>${esc(r.name)}</td><td>${esc(r.branch)}</td><td class="${r.status === 'In progress' ? 'warn' : r.status === 'Finished' ? 'att-P' : 'att-A'}">${r.status}${r.finish_reason ? ' · ' + esc(r.finish_reason) : ''}</td><td>${r.online ? '<span class="ok">● online</span>' : r.status === 'In progress' ? '<span class="bad">offline</span>' : ''}</td><td>${r.score}</td><td>${r.submissions}</td><td class="${r.violations ? 'bad' : ''}"><b>${r.violations}</b></td><td class="row" style="gap:4px;flex-wrap:nowrap">${actions(r)}</td></tr>`).join('')}</tbody></table></div>`;
    };
    draw(d); timers.push(setInterval(async () => { try { draw(await api('GET', `/api/admin/exams/${id}/report`)); } catch {} }, 10000));
  }
  if (tab === 'violations') {
    const v = (await api('GET', `/api/admin/exams/${id}/violations`)).violations;
    const types = {}; v.forEach((x) => types[x.type] = (types[x.type] || 0) + 1);
    tc.innerHTML = `<div class="row" style="margin-bottom:10px">${Object.entries(types).map(([t, n]) => `<span class="pill bad">${esc(t)}: ${n}</span>`).join('') || '<span class="muted">No violations recorded.</span>'}</div>
     <div class="tscroll"><table><thead><tr><th>Time</th><th>Roll</th><th>Name</th><th>Branch</th><th>Type</th><th>Detail</th><th>Counted</th></tr></thead><tbody>${v.map((x) => `<tr><td class="small">${fmt(x.ts)}</td><td>${esc(x.roll)}</td><td>${esc(x.name)}</td><td>${esc(x.branch)}</td><td class="bad">${esc(x.type)}</td><td class="small">${esc(x.detail)}</td><td>${x.counted ? 'yes' : 'no'}</td></tr>`).join('')}</tbody></table></div>`;
  }
  if (tab === 'similarity') {
    const go = async (th) => {
      tc.innerHTML = '<p class="muted">Comparing submissions…</p>';
      const r = await api('GET', `/api/admin/exams/${id}/similarity?threshold=${th}`);
      tc.innerHTML = `<div class="row" style="margin-bottom:10px">Flag pairs with similarity ≥ <select id="th">${[0.7, 0.75, 0.8, 0.85, 0.9, 0.95].map((x) => `<option ${x == th ? 'selected' : ''} value="${x}">${Math.round(x * 100)}%</option>`).join('')}</select><span class="small muted">Code is compared after removing comments, string contents and variable names, so renaming variables does not hide copying.</span></div>
       <div class="tscroll"><table><thead><tr><th>Question</th><th>Similarity</th><th>Language</th><th>Student A</th><th>Student B</th></tr></thead><tbody>${r.pairs.map((p) => `<tr><td>${esc(p.problem)}</td><td class="${p.similarity >= 90 ? 'bad' : 'warn'}"><b>${p.similarity}%</b></td><td>${esc(langName(p.lang))}</td><td>${esc(p.a.roll)} ${esc(p.a.name)} <button class="sm" data-code="${p.a.sub_id}">Code</button></td><td>${esc(p.b.roll)} ${esc(p.b.name)} <button class="sm" data-code="${p.b.sub_id}">Code</button></td></tr>`).join('') || '<tr><td colspan="5" class="muted">No suspicious pairs at this threshold.</td></tr>'}</tbody></table></div>
       <p class="small muted">Very short solutions are skipped because simple programs naturally look alike. Review flagged code before taking action.</p>`;
      $('#th').onchange = () => go($('#th').value);
    };
    go(0.85);
  }
  if (tab === 'shortlist') {
    tc.innerHTML = `<div class="card"><div class="row"><label class="f">Minimum score %<input id="mp" type="number" value="60" min="0" max="100" style="width:110px"></label><label class="f">Maximum violations<input id="mv" type="number" value="${Math.max(0, E.settings.max_violations - 2)}" min="0" style="width:110px"></label>
      <button class="pri" id="sl" style="align-self:end">Apply</button><button id="sc" style="align-self:end">Download shortlist CSV</button></div><p class="small muted">Students closed for violations are always excluded.</p><div id="slr"></div></div>`;
    const f = () => { const mp = +$('#mp').value, mv = +$('#mv').value; const L = d.rows.filter((r) => r.status !== 'Absent' && r.percent >= mp && r.violations <= mv && r.finish_reason !== 'violations');
      $('#slr').innerHTML = `<p><b>${L.length}</b> of ${S.attended} students shortlisted.</p><table><tr><th>Rank</th><th>Roll</th><th>Name</th><th>Branch</th><th>Score</th><th>%</th><th>Violations</th></tr>${L.map((r) => `<tr><td>${r.rank}</td><td>${esc(r.roll)}</td><td>${esc(r.name)}</td><td>${esc(r.branch)}</td><td>${r.score}</td><td>${r.percent}</td><td>${r.violations}</td></tr>`).join('')}</table>`; };
    $('#sl').onclick = f; $('#sc').onclick = () => dl(`/api/admin/export/shortlist.csv?exam=${id}&min_pct=${$('#mp').value}&max_v=${$('#mv').value}`); f();
  }
  if (tab === 'malpractice') {
    const m = await api('GET', `/api/admin/exams/${id}/malpractice`);
    const term = m.students.filter((x) => x.finish_reason === 'malpractice' || x.finish_reason === 'violations');
    const rem = m.exam.settings.mode === 'remote' || m.exam.settings.webcam;
    tc.innerHTML = `<div class="tiles"><div class="tile r"><span>Terminated for malpractice</span><b>${term.length}</b></div><div class="tile g"><span>Warned (not terminated)</span><b>${m.students.filter((x) => x.violations > 0 && !term.includes(x)).length}</b></div><div class="tile o"><span>Clean attempts</span><b>${m.students.filter((x) => !x.violations).length}</b></div>${rem ? `<div class="tile"><span>Missing identity photo</span><b>${m.students.filter((x) => !x.id_photo).length}</b></div>` : ''}</div>
     ${m.students.map((x) => `<div class="card" style="margin-bottom:10px;${x.finish_reason === 'malpractice' || x.finish_reason === 'violations' ? 'border-color:var(--red)' : ''}"><div class="row"><b>${esc(x.name)}</b><span class="muted small">${esc(x.roll)} · ${esc(x.branch)}</span>${x.finish_reason === 'malpractice' || x.finish_reason === 'violations' ? '<span class="pill bad">TERMINATED — malpractice</span>' : x.violations ? `<span class="pill warn">${x.violations} warning(s)</span>` : '<span class="pill ok">clean</span>'}<span class="sp"></span>${rem ? `<span class="small muted">${x.snapshots} photo(s)${x.id_photo ? '' : ' · <b class="bad">no ID photo</b>'}</span><button class="sm nv" data-snaps="${x.user_id}">View photos</button>` : ''}</div>
      ${x.events.length ? `<table style="margin-top:6px">${x.events.map((v) => `<tr><td class="small" style="width:160px">${fmt(v.ts)}</td><td class="${v.counted ? 'bad' : 'muted'} small" style="width:140px">${esc(v.type)}</td><td class="small">${esc(v.detail)}${v.counted ? '' : ' (logged only)'}</td></tr>`).join('')}</table>` : ''}<div class="snaps" id="sn${x.user_id}"></div></div>`).join('') || '<p class="muted">Nobody has started this exam yet.</p>'}`;
    tc.addEventListener('click', async (ev) => {
      const b = ev.target.closest('[data-snaps]'); if (!b) return; const box = $('#sn' + b.dataset.snaps);
      if (box.innerHTML) { box.innerHTML = ''; return; }
      const r = await api('GET', `/api/admin/snapshots/${id}/${b.dataset.snaps}`);
      box.innerHTML = `<div class="row" style="margin-top:8px;align-items:flex-start">${r.snapshots.map((p) => `<figure style="margin:0;width:168px"><img loading="lazy" src="/api/admin/snapfile/${p.id}" alt="" style="width:160px;border-radius:6px;border:3px solid ${p.kind === 'event' ? 'var(--red)' : p.kind === 'id' ? 'var(--gold)' : 'var(--line)'}"><figcaption class="small muted">${new Date(p.ts * 1000).toLocaleTimeString()} · ${p.kind === 'id' ? 'ID photo' : p.kind === 'event' ? '<b class="bad">' + esc(p.note || 'violation') + '</b>' : 'periodic'}</figcaption></figure>`).join('') || '<span class="muted">No photos.</span>'}</div>`;
    });
  }
  if (tab === 'attendance') {
    const P = d.rows.filter((r) => r.status !== 'Absent'), A = d.rows.filter((r) => r.status === 'Absent');
    const brs = {}; d.rows.forEach((r) => { const b = brs[r.branch] = brs[r.branch] || [0, 0]; b[1]++; if (r.status !== 'Absent') b[0]++; });
    tc.innerHTML = `<div class="grid g2"><div class="card"><h3>Branch-wise attendance</h3>${Object.entries(brs).map(([b, [p, t]]) => `<div class="hrow"><span>${esc(b)}</span>${bar(p, t)}<span>${p}/${t}</span></div>`).join('')}</div>
     <div class="card"><h3 class="bad">Absent (${A.length})</h3><table>${A.map((r) => `<tr><td>${esc(r.roll)}</td><td>${esc(r.name)}</td><td>${esc(r.branch)}</td></tr>`).join('') || '<tr><td class="muted">Nobody</td></tr>'}</table></div>
     <div class="card"><h3 class="ok">Present (${P.length})</h3><table>${P.map((r) => `<tr><td>${esc(r.roll)}</td><td>${esc(r.name)}</td><td>${esc(r.branch)}</td><td class="small muted">started ${fmt(r.started)}</td></tr>`).join('')}</table></div></div>`;
  }
}

/* ======================================================= ADMIN: attendance */
async function aAttendance() {
  const d = await api('GET', '/api/admin/attendance');
  const brs = [...new Set(d.rows.map((r) => r.branch))].sort();
  app.innerHTML = `<div class="head"><div><h2>Attendance register</h2><p class="muted">P = present · A = absent (registered or eligible but did not start) · NR = not registered · – = not eligible. Practice days count days with any activity in the last 30 days.</p></div><button class="pri" id="ex">Download CSV</button></div>
   <div class="row" style="margin-bottom:10px"><select id="b"><option value="">All branches</option>${brs.map((b) => `<option>${esc(b)}</option>`).join('')}</select><label class="f" style="flex-direction:row;align-items:center;gap:6px">Show below <input id="lt" type="number" value="100" style="width:70px"> % only</label></div>
   <div class="tscroll"><table><thead><tr><th>Roll</th><th>Name</th><th>Branch</th>${d.exams.map((e) => `<th title="${esc(e.title)}">${esc(e.title.slice(0, 14))}<div class="small" style="font-weight:400">${fmt(e.start_ts).slice(0, 6)}</div></th>`).join('')}<th>Present</th><th>%</th><th>Practice days</th></tr></thead><tbody id="tb"></tbody></table></div>`;
  const draw = () => { const b = $('#b').value, lt = +$('#lt').value;
    $('#tb').innerHTML = d.rows.filter((r) => (!b || r.branch === b) && (r.pct == null || r.pct <= lt)).map((r) => `<tr class="click" data-href="#a-student/${r.id}"><td>${esc(r.roll)}</td><td>${esc(r.name)}</td><td>${esc(r.branch)}</td>${r.marks.map((m) => `<td class="att-${m}">${m}</td>`).join('')}<td>${r.present}/${r.held}</td><td class="${r.pct != null && r.pct < 75 ? 'bad' : 'ok'}">${r.pct ?? '—'}</td><td>${r.practice_days_30}</td></tr>`).join(''); };
  $('#b').oninput = draw; $('#lt').oninput = draw; $('#ex').onclick = () => dl('/api/admin/export/attendance.csv'); draw();
}

/* ======================================================= ADMIN: settings */
async function aSettings() {
  const s = await api('GET', '/api/admin/settings');
  app.innerHTML = `<div class="grid g2" style="max-width:1100px"><form class="card grid" style="gap:10px" id="f"><h3>Platform settings</h3>
    <label class="f">College name<input name="college" value="${esc(s.college)}"></label><label class="f">Department<input name="department" value="${esc(s.department)}"></label>
    <label class="f">Topics (one per line — used when adding questions)<textarea name="topics" rows="10">${esc(s.topics.join('\n'))}</textarea></label>
    <label class="ck"><input type="checkbox" name="registration_open" ${s.registration_open ? 'checked' : ''}> Students can self-register</label>
    <label class="ck"><input type="checkbox" name="auto_approve" ${s.auto_approve ? 'checked' : ''}> Approve self-registrations automatically</label>
    <label class="ck"><input type="checkbox" name="practice_block_copy" ${s.practice_block_copy ? 'checked' : ''}> Block copy-paste in practice mode too</label>
    <h3 style="margin-top:10px">Platform maintainer (shown on every page)</h3>
    <label class="f">Name<input name="maintainer_name" value="${esc(s.maintainer_name || '')}"></label>
    <div class="grid g2" style="gap:10px"><label class="f">Designation<input name="maintainer_designation" value="${esc(s.maintainer_designation || '')}"></label><label class="f">Contact number<input name="maintainer_phone" value="${esc(s.maintainer_phone || '')}"></label></div>
    <h3 style="margin-top:10px">🏠 Home access link</h3>
    <label class="f">Link students use from home (filled automatically by <code>autostart\\start_home_access_windows.bat</code>, or type your cloud / college address)<input name="home_link_manual" value="${esc(s.home_link_manual || '')}" placeholder="${esc(s.home_link || 'https://…')}"></label>
    <h3 style="margin-top:10px">✨ AI question generator</h3>
    <label class="f">Provider<select name="ai_provider"><option value="">Off</option><option value="anthropic" ${s.ai_provider === 'anthropic' ? 'selected' : ''}>Anthropic Claude (recommended)</option><option value="openai" ${s.ai_provider === 'openai' ? 'selected' : ''}>OpenAI-compatible (OpenAI, Groq, OpenRouter, local Ollama…)</option></select></label>
    <label class="f">API key<input name="ai_api_key" value="${esc(s.ai_api_key || '')}" placeholder="paste your key (not needed for local Ollama)" autocomplete="off"></label>
    <label class="f">Model<input name="ai_model" value="${esc(s.ai_model || '')}" placeholder="e.g. claude-sonnet-5-5 · gpt-4o · qwen2.5-coder:14b"></label>
    <label class="f">Base URL (only for OpenAI-compatible; leave empty for official APIs)<input name="ai_base_url" value="${esc(s.ai_base_url || '')}" placeholder="e.g. http://localhost:11434/v1 for Ollama"></label>
    <div class="row"><button class="pri">Save settings</button><button type="button" id="aitest">Test AI connection</button><span id="aim" class="small"></span></div>
    <p class="small muted">The key is stored only on this server and is never shown to students. Generating questions needs internet access from the server (except for local Ollama).</p></form>
   <div class="grid" style="gap:14px;align-content:start"><form class="card" id="pw"><h3>Change trainer password</h3><label class="f">Current password<input type="password" name="old"></label><label class="f" style="margin-top:8px">New password<input type="password" name="new" minlength="6"></label><button class="nv" style="margin-top:10px">Update</button></form>
    <div class="card"><h3>Compilers on this server</h3><table>${Object.entries(s.tools).map(([k, v]) => `<tr><th>${esc(langName(k))}</th><td class="${v ? 'ok' : 'bad'}">${esc(v || 'Not installed — this language will not work')}</td></tr>`).join('')}</table></div></div></div>`;
  $('#f').onsubmit = async (e) => { e.preventDefault(); const fd = new FormData(e.target); await api('PUT', '/api/admin/settings', { college: fd.get('college'), department: fd.get('department'), topics: fd.get('topics').split('\n').map((x) => x.trim()).filter(Boolean), maintainer_name: fd.get('maintainer_name').trim(), maintainer_designation: fd.get('maintainer_designation').trim(), maintainer_phone: fd.get('maintainer_phone').trim(), home_link_manual: fd.get('home_link_manual').trim(), registration_open: !!fd.get('registration_open'), auto_approve: !!fd.get('auto_approve'), practice_block_copy: !!fd.get('practice_block_copy'),
    ai_provider: fd.get('ai_provider'), ai_api_key: fd.get('ai_api_key'), ai_model: fd.get('ai_model').trim(), ai_base_url: fd.get('ai_base_url').trim() }); CFG = await api('GET', '/api/config'); brand(); toast('Settings saved'); };
  $('#aitest').onclick = async () => { $('#aim').textContent = 'Testing… (save settings first)'; const r = await api('POST', '/api/admin/ai/test'); $('#aim').textContent = r.ok ? '✓ Connected: ' + r.reply : '✗ ' + r.error; $('#aim').className = 'small ' + (r.ok ? 'ok' : 'bad'); };
  $('#pw').onsubmit = async (e) => { e.preventDefault(); try { await api('POST', '/api/me/password', Object.fromEntries(new FormData(e.target))); toast('Password updated'); e.target.reset(); } catch (er) { toast(er.message, 1); } };
}

/* ======================================================= leaderboard, rankings, about */
const CREDIT_HELP = (r) => `<ul class="small"><li>Each practice problem solved: <b>Easy ${r.Easy}</b>, <b>Medium ${r.Medium}</b>, <b>Hard ${r.Hard}</b> credits</li>
  <li>Solved on the first submission: <b>+${Math.round(r.first_try_bonus * 100)}%</b> bonus</li><li>Each hint opened on that problem: <b>−${Math.round(r.hint_penalty * 100)}%</b> (never below ${Math.round(r.hint_floor * 100)}%)</li>
  <li>Exams: up to <b>${r.exam_weight}</b> credits per exam, in proportion to your score</li><li>Exam terminated for malpractice: <b>−${r.malpractice_penalty}</b> credits</li></ul>`;
async function viewLeaderboard() {
  const br = store.get('vcp:lbb') || '';
  const d = await api('GET', '/api/leaderboard' + (br ? '?branch=' + encodeURIComponent(br) : ''));
  const me = d.me;
  app.innerHTML = `<div class="head"><div><h2>🏆 Leaderboard</h2><p class="muted">${d.total} students ranked by credit points · updates every 30 seconds</p></div>
    <select id="lbb"><option value="">All branches</option>${d.branches.map((b) => `<option ${b === br ? 'selected' : ''}>${esc(b)}</option>`).join('')}</select></div>
   ${me ? `<div class="card standing"><div><span class="small muted">Your rank${br ? ' in ' + esc(br) : ''}</span><b>#${me.rank}</b><span class="small muted">overall #${me.overall_rank}</span></div><div><span class="small muted">Credits</span><b>${me.credits}</b><span class="small muted">${me.solved} solved</span></div><div><span class="small muted">Readiness</span><b class="rd">${esc(me.readiness)}</b><span class="small muted">&nbsp;</span></div><div><span class="small muted">Streak</span><b>${me.streak}🔥</b><span class="small muted">days</span></div></div>` : ''}
   <div class="grid" style="grid-template-columns:minmax(0,1fr) 320px;gap:14px;align-items:start">
    <div class="card"><div class="tscroll"><table><thead><tr><th>Rank</th><th>Student</th><th>Branch</th><th>Year</th><th>Credits</th><th>Solved</th><th>E / M / H</th><th>Streak</th><th>Readiness</th></tr></thead><tbody>
     ${d.top.map((r) => `<tr class="${r.me ? 'mine' : ''}"><td><b>${r.rank <= 3 ? ['🥇', '🥈', '🥉'][r.rank - 1] : r.rank}</b></td><td>${esc(r.name)}${r.me ? ' <span class="small ok">(you)</span>' : ''}</td><td>${esc(r.branch || '')}</td><td>${esc(r.year || '')}</td><td><b>${r.credits}</b></td><td>${r.solved}</td><td class="small">${r.easy} / ${r.medium} / ${r.hard}</td><td>${r.streak}</td><td class="small">${esc(r.readiness)}</td></tr>`).join('') || '<tr><td colspan="9" class="muted">No students yet.</td></tr>'}</tbody></table></div></div>
    <div class="card"><h3>How credits work</h3>${CREDIT_HELP(d.rules)}<h3 style="margin-top:10px">Readiness levels</h3><ul class="small"><li><b>Service-ready</b>: 15+ problems solved</li><li><b>Specialist-ready</b>: 30+ solved incl. 10+ specialist/product level</li><li><b>Product-ready</b>: 50+ solved incl. 10+ product level</li></ul><p class="small muted">Copying code doesn't help: credits come only from your own accepted solutions, and hints reduce them.</p></div></div>`;
  $('#lbb').onchange = (e) => { store.set('vcp:lbb', e.target.value); route(); };
  timers.push(setInterval(() => { if (location.hash === '#leaderboard') route(); }, 60000));
}
async function aRankings() {
  const d = await api('GET', '/api/admin/rankings'); const R = d.rows;
  const f = JSON.parse(store.get('vcp:rkf') || '{}');
  const opt = (k) => [...new Set(R.map((r) => r[k]).filter(Boolean))].sort();
  const COLS = [['rank', 'Rank'], ['roll', 'Roll'], ['name', 'Name'], ['branch', 'Br.'], ['section', 'Sec'], ['year', 'Yr'], ['credits', 'Credits'], ['readiness', 'Readiness'], ['solved', 'Solved'], ['easy', 'E'], ['medium', 'M'], ['hard', 'H'],
    ['tier3', 'Product-lvl'], ['first_try', '1st try'], ['hint_solves', 'With hints'], ['median_solve_min', 'Solve min'], ['acceptance', 'Accept %'], ['streak', 'Streak'], ['active_days_30', 'Active 30d'], ['exams_attended', 'Exams'], ['exam_avg_pct', 'Exam avg %'], ['violations', 'Viol.'], ['malpractice', 'Malpr.'], ['phone', 'Phone'], ['email', 'Email']];
  app.innerHTML = `<div class="head"><div><h2>Student rankings</h2><p class="muted">Rank-wise complete details of every active student · ranked by credits, then problems solved, then speed</p></div>
    <div class="row"><button id="csv">Export CSV (Excel)</button></div></div>
   <div class="row" style="margin-bottom:10px;flex-wrap:wrap;gap:8px"><input id="q" placeholder="Search name / roll" value="${esc(f.q || '')}">
    <select id="b"><option value="">All branches</option>${opt('branch').map((x) => `<option ${f.b === x ? 'selected' : ''}>${esc(x)}</option>`).join('')}</select>
    <select id="y"><option value="">All years</option>${opt('year').map((x) => `<option ${f.y === x ? 'selected' : ''}>${esc(x)}</option>`).join('')}</select>
    <select id="s"><option value="">All sections</option>${opt('section').map((x) => `<option ${f.s === x ? 'selected' : ''}>${esc(x)}</option>`).join('')}</select>
    <select id="r"><option value="">All readiness levels</option>${opt('readiness').map((x) => `<option ${f.r === x ? 'selected' : ''}>${esc(x)}</option>`).join('')}</select>
    <label class="small">Top <input id="n" type="number" min="1" value="${f.n || ''}" style="width:70px" placeholder="all"></label><span id="cnt" class="small muted"></span></div>
   <div class="card" style="padding:0"><div class="tscroll" style="max-height:70vh"><table class="rk"><thead><tr>${COLS.map(([k, l]) => `<th data-k="${k}" class="click">${l}</th>`).join('')}</tr></thead><tbody id="tb"></tbody></table></div></div>
   <div class="card" style="margin-top:12px"><h3>Credit rules</h3>${CREDIT_HELP(d.rules)}</div>`;
  let sortK = 'rank', asc = true;
  const draw = () => {
    const q = $('#q').value.toLowerCase(), b = $('#b').value, y = $('#y').value, s = $('#s').value, r = $('#r').value, n = parseInt($('#n').value) || 0;
    store.set('vcp:rkf', JSON.stringify({ q, b, y, s, r, n: n || '' }));
    let L = R.filter((x) => (!q || (x.name + ' ' + x.roll).toLowerCase().includes(q)) && (!b || x.branch === b) && (!y || x.year === y) && (!s || x.section === s) && (!r || x.readiness === r));
    L = [...L].sort((a, c) => { const A = a[sortK], C = c[sortK]; const v = A == null ? 1 : C == null ? -1 : (typeof A === 'number' ? A - C : String(A).localeCompare(String(C))); return asc ? v : -v; });
    if (n) L = L.slice(0, n);
    $('#cnt').textContent = L.length + ' students';
    $('#tb').innerHTML = L.map((x) => `<tr class="click" data-href="#a-student/${x.id}">${COLS.map(([k]) => `<td class="${k === 'credits' ? 'b' : ''} ${k === 'malpractice' && x[k] ? 'bad' : ''}">${x[k] == null ? '—' : esc(String(x[k]))}</td>`).join('')}</tr>`).join('') || `<tr><td colspan="${COLS.length}" class="muted">No students match.</td></tr>`;
  };
  ['#q', '#b', '#y', '#s', '#r', '#n'].forEach((k) => $(k).oninput = draw);
  app.querySelector('thead').onclick = (e) => { const th = e.target.closest('[data-k]'); if (!th) return; const k = th.dataset.k; asc = sortK === k ? !asc : ['rank', 'roll', 'name', 'branch', 'section', 'year', 'median_solve_min', 'violations', 'malpractice'].includes(k); sortK = k; draw(); };
  $('#tb').onclick = (e) => { const tr = e.target.closest('[data-href]'); if (tr) location.hash = tr.dataset.href.slice(1); };
  $('#csv').onclick = () => dl('/api/admin/export/rankings.csv' + ($('#b').value ? '?branch=' + encodeURIComponent($('#b').value) : ''));
  draw();
}
function viewAbout() {
  app.innerHTML = `<div class="card" style="max-width:860px;margin:0 auto"><h2>About VIEW CodePrep</h2>
   <p>${esc(CFG.college)} · ${esc(CFG.department)}</p>
   <p>Coding practice and proctored assessment platform for placement preparation: practice problems for every hiring level (service, specialist/digital and product companies), hidden test cases with time limits, strict exams with malpractice detection, credit points and rank-wise reports.</p>
   <h3>Maintenance &amp; support</h3><p><b>${esc(CFG.maintainer_name)}</b><br>${esc(CFG.maintainer_designation)}<br>📞 <a href="tel:${esc(CFG.maintainer_phone)}">${esc(CFG.maintainer_phone)}</a></p>
   ${CFG.home_link ? `<h3>Access from home</h3><p>Use <a href="${esc(CFG.home_link)}">${esc(CFG.home_link)}</a> when you are outside the college network.</p>` : ''}
   <h3>Quick help</h3><ul><li><b>Practice</b>: pick a problem, write code, <i>Run</i> checks the sample tests, <i>Submit</i> checks all hidden tests.</li><li>Read input from standard input and print only the answer. In Java, use <code>public class Main</code>.</li>
   <li>Time limits: about 2 s per test for C/C++; Java and Python get extra time automatically.</li><li>Your rank depends on your own accepted solutions; hints reduce credits; copying is blocked.</li></ul>
   <p><a href="#${ME ? (ME.role === 'admin' ? 'a-dash' : 'home') : 'login'}"><button>Back</button></a></p></div>`;
}

/* ======================================================= router */
function footer() {
  let f = $('#foot'); if (!f) { f = document.createElement('footer'); f.id = 'foot'; document.body.appendChild(f); }
  f.innerHTML = `<span>${esc(CFG.college)} · ${esc(CFG.department)}</span><span>Platform maintained by <b>${esc(CFG.maintainer_name)}</b>, ${esc(CFG.maintainer_designation)} · 📞 <a href="tel:${esc(CFG.maintainer_phone)}">${esc(CFG.maintainer_phone)}</a> · <a href="#about">About &amp; help</a></span>`;
}
function brand() { footer(); $('#college').textContent = CFG.college; $('#dept').innerHTML = `${esc(CFG.department)} · <b>CodePrep</b> coding &amp; assessment platform`; document.title = 'CodePrep · ' + CFG.college; }
async function route() {
  clearTimers(); app.onclick = null;
  const [h, a, b] = location.hash.slice(1).split('/');
  if (!ME && !['login', 'register', 'about'].includes(h)) { location.hash = 'login'; return; }
  renderNav();
  try {
    if (h === 'login') return viewLogin(false);
    if (h === 'register') return viewLogin(true);
    if (h === 'about' && !ME) return viewAbout();
    const admin = ME.role === 'admin';
    if (h.startsWith('a-') && !admin) { location.hash = 'home'; return; }
    switch (h) {
      case 'home': return admin ? (location.hash = 'a-dash') : viewHome();
      case 'exams': return viewExams();
      case 'exam': return viewExam(a);
      case 'result': return viewResult(a);
      case 'practice': return viewPractice(a);
      case 'profile': return viewProfile();
      case 'leaderboard': return viewLeaderboard();
      case 'a-rank': return aRankings();
      case 'about': return viewAbout();
      case 'a-dash': return aDash();
      case 'a-students': return aStudents();
      case 'a-student': return aStudent(a);
      case 'a-bank': return aBank();
      case 'a-problem': return aProblem(a, b);
      case 'a-exams': return aExams();
      case 'a-exam': return aExam(a);
      case 'a-report': return aReport(a, b || 'results');
      case 'a-attendance': return aAttendance();
      case 'a-settings': return aSettings();
      case 'a-ai': return aAI();
      default: location.hash = admin ? 'a-dash' : 'home';
    }
  } catch (e) { app.innerHTML = `<div class="card bad">${esc(e.message)}</div>`; }
}
addEventListener('hashchange', route);
(async () => {
  CFG = await api('GET', '/api/config'); brand();
  try { ME = (await api('GET', '/api/me')).user; } catch { ME = null; }
  if (!location.hash) location.hash = ME ? (ME.role === 'admin' ? 'a-dash' : 'home') : 'login'; else route();
})();
})();
