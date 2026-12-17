#!/usr/bin/env python3
"""VIEW CodePrep - coding practice and proctored exam platform.

Run:  python3 server.py            (http://0.0.0.0:8080)
      python3 server.py --port 9000
Needs only Python 3.9+ plus gcc, g++ and a JDK for C, C++ and Java.
"""
import os, re, io, csv, json, time, hmac, sqlite3, secrets, hashlib, threading, argparse, difflib, mimetypes, random, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
import judge, ai, base64
from collections import defaultdict

ROOT = os.path.dirname(os.path.abspath(__file__))
STATIC = os.path.join(ROOT, "static")
DB_PATH = os.environ.get("VCP_DB", os.path.join(ROOT, "data", "codeprep.db"))
DEFAULT_TOPICS = ["Basics & I/O", "Arrays", "Strings", "Math", "Searching", "Sorting", "Hashing", "Recursion & Backtracking", "Stacks & Queues",
                  "Linked Lists", "Trees", "Graphs", "Greedy", "Dynamic Programming", "Bit Manipulation", "Matrix", "Pattern Programs"]
DIFF_POINTS = {"Easy": 10, "Medium": 20, "Hard": 30}
DIFF_TIER = {"Easy": "service-basic", "Medium": "service-advanced", "Hard": "premium"}
TIER_LABEL = {"service-basic": "Service (3–4.5 LPA)", "service-advanced": "Specialist / Digital (5–9 LPA)", "premium": "Product / Premium (10+ LPA)"}
MAINTAINER = {"maintainer_name": "Dr. E. Uma Shankar Rao", "maintainer_designation": "Associate Professor & Head Training", "maintainer_phone": "8885411100"}

# ------------------------------------------------------------------ database
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
if os.name != "nt":
    # student programs run as another user and must not read the database: lock the data folder,
    # or (if the database sits in a shared folder such as /tmp) at least the database files themselves
    _dd = os.path.dirname(os.path.abspath(DB_PATH))
    try:
        if os.path.basename(_dd) not in ("tmp", "") and not (os.stat(_dd).st_mode & 0o1000): os.chmod(_dd, 0o700)
    except OSError: pass
_db = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=30)
if os.name != "nt":
    try: os.chmod(DB_PATH, 0o600)    # WAL/SHM files created later inherit this mode
    except OSError: pass
_db.row_factory = sqlite3.Row
_lock = threading.RLock()
_db.execute("PRAGMA journal_mode=WAL")
_db.execute("PRAGMA foreign_keys=ON")


def q(sql, args=()):
    with _lock:
        return [dict(r) for r in _db.execute(sql, args).fetchall()]


def q1(sql, args=()):
    r = q(sql, args)
    return r[0] if r else None


def ex(sql, args=()):
    with _lock:
        c = _db.execute(sql, args)
        _db.commit()
        return c.lastrowid


SCHEMA = """
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, role TEXT NOT NULL DEFAULT 'student', roll TEXT UNIQUE NOT NULL, name TEXT NOT NULL,
  email TEXT, phone TEXT, branch TEXT, section TEXT, year TEXT, salt TEXT, pw TEXT, status TEXT NOT NULL DEFAULT 'active', created REAL);
CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, user_id INTEGER REFERENCES users(id) ON DELETE CASCADE, created REAL, last_seen REAL, ip TEXT, ua TEXT);
CREATE TABLE IF NOT EXISTS settings(k TEXT PRIMARY KEY, v TEXT);
CREATE TABLE IF NOT EXISTS problems(id INTEGER PRIMARY KEY, title TEXT, topic TEXT, difficulty TEXT, statement TEXT, input_format TEXT, output_format TEXT,
  constraints TEXT, time_limit REAL DEFAULT 2, points INTEGER DEFAULT 10, tests TEXT, practice INTEGER DEFAULT 1, created_by INTEGER, created REAL, updated REAL);
CREATE TABLE IF NOT EXISTS exams(id INTEGER PRIMARY KEY, title TEXT, description TEXT, start_ts REAL, duration_min INTEGER, branches TEXT, problems TEXT,
  settings TEXT, require_reg INTEGER DEFAULT 1, reg_deadline REAL, created_by INTEGER, created REAL);
CREATE TABLE IF NOT EXISTS exam_regs(exam_id INTEGER REFERENCES exams(id) ON DELETE CASCADE, user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
  registered REAL, started REAL, finished REAL, finish_reason TEXT, violations INTEGER DEFAULT 0, last_hb REAL, ip TEXT, order_seed INTEGER, PRIMARY KEY(exam_id, user_id));
CREATE TABLE IF NOT EXISTS submissions(id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(id) ON DELETE CASCADE, problem_id INTEGER, exam_id INTEGER,
  lang TEXT, code TEXT, verdict TEXT, passed INTEGER, total INTEGER, score REAL, max_ms INTEGER, created REAL);
CREATE TABLE IF NOT EXISTS violations(id INTEGER PRIMARY KEY, exam_id INTEGER, user_id INTEGER, type TEXT, detail TEXT, ts REAL, counted INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS activity(user_id INTEGER, day TEXT, first_ts REAL, last_ts REAL, actions INTEGER DEFAULT 0, PRIMARY KEY(user_id, day));
CREATE TABLE IF NOT EXISTS snapshots(id INTEGER PRIMARY KEY, exam_id INTEGER, user_id INTEGER, ts REAL, kind TEXT, path TEXT, note TEXT);
CREATE TABLE IF NOT EXISTS ai_jobs(id INTEGER PRIMARY KEY, params TEXT, status TEXT, total INTEGER, done INTEGER DEFAULT 0, log TEXT DEFAULT '', created REAL, finished REAL, created_by INTEGER);
CREATE TABLE IF NOT EXISTS ai_drafts(id INTEGER PRIMARY KEY, job_id INTEGER, data TEXT, verified INTEGER, report TEXT, status TEXT DEFAULT 'new', problem_id INTEGER, created REAL);
CREATE TABLE IF NOT EXISTS hint_uses(user_id INTEGER, problem_id INTEGER, n INTEGER, ts REAL, PRIMARY KEY(user_id, problem_id, n));
CREATE TABLE IF NOT EXISTS practice_opens(user_id INTEGER, problem_id INTEGER, first_ts REAL, PRIMARY KEY(user_id, problem_id));
CREATE INDEX IF NOT EXISTS snap_eu ON snapshots(exam_id, user_id);
CREATE INDEX IF NOT EXISTS sub_user ON submissions(user_id, problem_id);
CREATE INDEX IF NOT EXISTS sub_exam ON submissions(exam_id, user_id);
CREATE INDEX IF NOT EXISTS vio_exam ON violations(exam_id, user_id);
"""
with _lock:
    _db.executescript(SCHEMA)
    _cols = [r[1] for r in _db.execute("PRAGMA table_info(problems)").fetchall()]
    if "meta" not in _cols:
        _db.execute("ALTER TABLE problems ADD COLUMN meta TEXT")
        _db.commit()
    if "subtopic" not in _cols:
        _db.execute("ALTER TABLE problems ADD COLUMN subtopic TEXT")
        _db.commit()
    if "tier" not in _cols:      # hiring/package level of each question (service-basic, service-advanced, premium)
        _db.execute("ALTER TABLE problems ADD COLUMN tier TEXT")
        for _id, _d, _m in _db.execute("SELECT id, difficulty, meta FROM problems").fetchall():
            try: _t = ((json.loads(_m or "{}") or {}).get("source") or {}).get("tier")
            except Exception: _t = None
            _db.execute("UPDATE problems SET tier=? WHERE id=?", (_t if _t in TIER_LABEL else DIFF_TIER.get(_d, "service-basic"), _id))
        _db.commit()
    if "n_tests" not in _cols:   # cached test counts so a large question bank lists quickly
        _db.execute("ALTER TABLE problems ADD COLUMN n_tests INTEGER")
        _db.execute("ALTER TABLE problems ADD COLUMN n_samples INTEGER")
        for (_id,) in _db.execute("SELECT id FROM problems").fetchall():
            _l = json.loads(_db.execute("SELECT tests FROM problems WHERE id=?", (_id,)).fetchone()[0] or "[]")
            _db.execute("UPDATE problems SET n_tests=?, n_samples=? WHERE id=?", (len(_l), sum(1 for x in _l if x.get("s")), _id))
        _db.commit()
SNAP_DIR = os.path.join(os.path.dirname(DB_PATH), "snapshots")
os.makedirs(SNAP_DIR, exist_ok=True)


def setting(k, default=None):
    r = q1("SELECT v FROM settings WHERE k=?", (k,))
    return json.loads(r["v"]) if r else default


def set_setting(k, v):
    ex("INSERT INTO settings(k,v) VALUES(?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v", (k, json.dumps(v)))


def hash_pw(pw, salt=None):
    salt = salt or secrets.token_hex(16)
    return salt, hashlib.pbkdf2_hmac("sha256", pw.encode(), salt.encode(), 120_000).hex()


def init_data():
    if setting("college") is None:
        set_setting("college", "VIGNAN'S INSTITUTE OF ENGINEERING FOR WOMEN")
        set_setting("department", "Department of Training & Placements")
        set_setting("topics", DEFAULT_TOPICS)
        set_setting("auto_approve", True)
        set_setting("registration_open", True)
        set_setting("practice_block_copy", True)
    for k_, v_ in MAINTAINER.items():
        if setting(k_) is None: set_setting(k_, v_)
    if not q1("SELECT id FROM users WHERE role='admin'"):
        pw = os.environ.get("VCP_ADMIN_PASSWORD", "admin@123")
        s, h = hash_pw(pw)
        ex("INSERT INTO users(role,roll,name,salt,pw,status,created) VALUES('admin','admin','Training & Placement Cell',?,?,'active',?)", (s, h, time.time()))
        print(f"  Created trainer login -> username: admin   password: {pw}   (change it after first login)")
    if not q1("SELECT id FROM problems LIMIT 1"):
        seed = os.path.join(ROOT, "seed", "problems.json")
        if os.path.exists(seed):
            for p in json.load(open(seed, encoding="utf-8")):
                save_problem(p, None)
            print(f"  Loaded {q1('SELECT COUNT(*) n FROM problems')['n']} starter problems into the question bank")
    load_packs(verbose=True)


PACK_DIR = os.path.join(ROOT, "seed", "packs")
_pack_lock = threading.Lock()


_pack_cache = {}


def _pack_index(fn):
    """[(title, release)] for a pack file, cached by modification time. Only this small index is kept in memory."""
    fp = os.path.join(PACK_DIR, fn); mt = os.path.getmtime(fp)
    c = _pack_cache.get(fn)
    if c and c[0] == mt: return c[1]
    data = json.load(open(fp, encoding="utf-8"))
    idx = [(str(p.get("title", "")), str(p.get("release") or "")) for p in data] if isinstance(data, list) else []
    del data
    _pack_cache[fn] = (mt, idx); return idx


def _pack_files():
    return sorted(f for f in os.listdir(PACK_DIR) if f.endswith(".json")) if os.path.isdir(PACK_DIR) else []


def load_packs(verbose=False):
    """Adds questions from seed/packs/*.json to the bank. Items with a future "release" date (YYYY-MM-DD)
    wait until that day; the server re-checks every hour, so scheduled questions appear automatically."""
    with _pack_lock:
        done = set(setting("packs_loaded", []) or []); items = set(setting("pack_items_loaded", []) or []); added = 0; td = today()
        for fn in _pack_files():
            if fn in done: continue
            try: idx = _pack_index(fn)
            except Exception as e:
                if verbose: print(f"  Could not read question pack {fn}: {e}")
                continue
            due = {t for t, rel in idx if fn + "::" + t not in items and rel <= td}
            pending = sum(1 for t, rel in idx if fn + "::" + t not in items and rel > td); n = 0
            if due:
                have = {r["title"] for r in q("SELECT title FROM problems")}
                for p in json.load(open(os.path.join(PACK_DIR, fn), encoding="utf-8")):
                    t = str(p.get("title", ""))
                    if t not in due: continue
                    try:
                        if t not in have: validate_problem(p); save_problem(p, None); n += 1; have.add(t)
                    except ApiError as e:
                        if verbose: print(f"  Skipped '{t}' in {fn}: {e.msg}")
                    items.add(fn + "::" + t)
            if pending == 0: done.add(fn); items = {k for k in items if not k.startswith(fn + "::")}
            if n and verbose: print(f"  Loaded question pack {fn}: {n} new problems" + (f" ({pending} scheduled for later)" if pending else ""))
            elif pending and verbose and not n: print(f"  Question pack {fn}: {pending} problems scheduled for release later")
            added += n
        set_setting("packs_loaded", sorted(done)); set_setting("pack_items_loaded", sorted(items))
        return added


def pack_status():
    done = set(setting("packs_loaded", []) or []); items = set(setting("pack_items_loaded", []) or []); out = []; td = today()
    for fn in _pack_files():
        try: idx = _pack_index(fn)
        except Exception: out.append({"file": fn, "error": "unreadable"}); continue
        sched = sorted(rel for t, rel in idx if rel > td and fn not in done and fn + "::" + t not in items)
        nxt = sched[0] if sched else None
        out.append({"file": fn, "total": len(idx), "released": len(idx) - len(sched), "scheduled": len(sched), "next_date": nxt, "next_count": sched.count(nxt) if nxt else 0})
    return out


def _pack_scheduler():
    while True:
        time.sleep(3600)
        try:
            n = load_packs()
            if n: print(f"  {n} scheduled question(s) released into the question bank")
        except Exception as e: print("  pack scheduler error:", e)


def save_problem(p, uid, pid=None):
    tests = [{"i": str(t.get("i", "")).replace("\r", ""), "o": judge.norm(str(t.get("o", ""))), "s": 1 if t.get("s") else 0} for t in p.get("tests", [])]
    diff = p.get("difficulty") if p.get("difficulty") in DIFF_POINTS else "Easy"
    vals = (str(p.get("title", "")).strip()[:200], str(p.get("topic", "General")).strip()[:80] or "General", diff, p.get("statement", ""), p.get("input_format", ""),
            p.get("output_format", ""), p.get("constraints", ""), float(p.get("time_limit") or 2), int(p.get("points") or DIFF_POINTS[diff]),
            json.dumps(tests), 1 if p.get("practice", 1) else 0)
    meta = p.get("meta") if isinstance(p.get("meta"), dict) else {}
    meta = {"hints": [str(h).strip() for h in (meta.get("hints") or []) if str(h).strip()][:5], "approach": str(meta.get("approach") or ""),
            "solutions": meta.get("solutions") or {}, **({"source": meta["source"]} if meta.get("source") else {}), **({"subtopic": meta["subtopic"]} if meta.get("subtopic") else {})}
    tier = p.get("tier") or (meta.get("source") or {}).get("tier")
    if tier not in TIER_LABEL: tier = DIFF_TIER.get(diff, "service-basic")
    vals = vals + (json.dumps(meta), len(tests), sum(1 for t in tests if t["s"]), tier, str(p.get("subtopic") or meta.get("subtopic") or "")[:80])
    if pid:
        ex("UPDATE problems SET title=?,topic=?,difficulty=?,statement=?,input_format=?,output_format=?,constraints=?,time_limit=?,points=?,tests=?,practice=?,meta=?,n_tests=?,n_samples=?,tier=?,subtopic=?,updated=? WHERE id=?", vals + (time.time(), pid))
        return pid
    return ex("INSERT INTO problems(title,topic,difficulty,statement,input_format,output_format,constraints,time_limit,points,tests,practice,meta,n_tests,n_samples,tier,subtopic,created_by,created,updated) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
              vals + (uid, time.time(), time.time()))

# ------------------------------------------------------------------ helpers
class ApiError(Exception):
    def __init__(self, code, msg): super().__init__(msg); self.code = code; self.msg = msg


def need(cond, msg, code=400):
    if not cond: raise ApiError(code, msg)


def today(ts=None):
    return datetime.datetime.fromtimestamp(ts or time.time()).strftime("%Y-%m-%d")


def pub_user(u):
    return {k: u.get(k) for k in ("id", "role", "roll", "name", "email", "phone", "branch", "section", "year", "status", "created")}


def problem_public(p, with_hidden_count=True):
    tests = json.loads(p["tests"] or "[]")
    return {"id": p["id"], "title": p["title"], "topic": p["topic"], "difficulty": p["difficulty"], "statement": p["statement"], "input_format": p["input_format"],
            "output_format": p["output_format"], "constraints": p["constraints"], "time_limit": p["time_limit"], "points": p["points"],
            "samples": [{"i": t["i"], "o": t["o"]} for t in tests if t.get("s")], "test_count": len(tests),
            "hint_count": len((json.loads(p.get("meta") or "{}") or {}).get("hints") or [])}


def exam_times(e):
    st = e["start_ts"]; en = st + e["duration_min"] * 60
    return st, en


def exam_status(e, now=None):
    now = now or time.time(); st, en = exam_times(e)
    return "upcoming" if now < st else "live" if now < en else "ended"


def exam_settings(e):
    s = {"max_violations": 4, "fullscreen": True, "block_copy": True, "show_results": "tests", "shuffle": True, "allow_resume": True,
         "late_entry_min": 15, "languages": list(judge.LANGS), "mode": "lab", "webcam": False, "snap_interval": 30, "single_screen": False,
         "noise": False, "face_check": True}
    s.update(json.loads(e.get("settings") or "{}"))
    return s


def exam_problem_list(e):
    return json.loads(e["problems"] or "[]")


def eligible(e, u):
    br = [b.strip().upper() for b in (e.get("branches") or "").split(",") if b.strip()]
    return not br or (u.get("branch") or "").upper() in br


def finalize_if_over(e, reg):
    """Close an attempt whose exam time is over."""
    if reg and reg.get("started") and not reg.get("finished") and time.time() > exam_times(e)[1] + 30:
        ex("UPDATE exam_regs SET finished=?, finish_reason='time-over' WHERE exam_id=? AND user_id=? AND finished IS NULL", (exam_times(e)[1], e["id"], reg["user_id"]))
        reg["finished"] = exam_times(e)[1]; reg["finish_reason"] = "time-over"
    return reg


def best_by_problem(subs):
    best = {}
    for s in subs:
        b = best.get(s["problem_id"])
        if b is None or s["score"] > b["score"] or (s["score"] == b["score"] and s["created"] < b["created"] and s["score"] > 0):
            best[s["problem_id"]] = s
    return best


_last_act = {}
def touch_activity(uid):
    now = time.time()
    if now - _last_act.get(uid, 0) < 60: return
    _last_act[uid] = now
    d = today(now)
    ex("INSERT INTO activity(user_id,day,first_ts,last_ts,actions) VALUES(?,?,?,?,1) ON CONFLICT(user_id,day) DO UPDATE SET last_ts=excluded.last_ts, actions=actions+1", (uid, d, now, now))


_rate = {}
def rate_limit(uid, key, gap):
    now = time.time(); k = (uid, key)
    need(now - _rate.get(k, 0) >= gap, f"Please wait {gap} seconds between runs.", 429)
    _rate[k] = now

# ------------------------------------------------------------------ routes
ROUTES = []
def route(method, pattern, role=None):
    def deco(fn):
        ROUTES.append((method, re.compile("^" + pattern + "$"), role, fn)); return fn
    return deco


@route("GET", "/api/config")
def r_config(h, m, u):
    return {"college": setting("college"), "department": setting("department"), "topics": setting("topics", DEFAULT_TOPICS),
            "languages": [{"id": k, "name": v["name"]} for k, v in judge.LANGS.items()], "starters": judge.STARTERS,
            "registration_open": setting("registration_open", True), "practice_block_copy": setting("practice_block_copy", True), "server_time": time.time(),
            "ai_enabled": bool(setting("ai_provider", "")) and (bool(setting("ai_api_key", "")) or setting("ai_provider", "") == "openai"),
            "tiers": TIER_LABEL, "home_link": public_link(), **{k: setting(k, v) for k, v in MAINTAINER.items()}}


@route("POST", "/api/register")
def r_register(h, m, u):
    b = h.body
    need(setting("registration_open", True), "Registration is closed. Contact the Training & Placement cell.")
    roll = str(b.get("roll", "")).strip().upper()
    need(re.fullmatch(r"[A-Z0-9\-]{4,20}", roll or ""), "Enter a valid roll number (letters and digits).")
    need(len(str(b.get("name", "")).strip()) >= 3, "Enter your full name.")
    need(len(str(b.get("password", ""))) >= 6, "Password must be at least 6 characters.")
    need(str(b.get("branch", "")).strip(), "Select your branch.")
    need(not q1("SELECT id FROM users WHERE roll=?", (roll,)), "This roll number is already registered. Please log in.")
    s, pw = hash_pw(b["password"])
    status = "active" if setting("auto_approve", True) else "pending"
    ex("INSERT INTO users(role,roll,name,email,phone,branch,section,year,salt,pw,status,created) VALUES('student',?,?,?,?,?,?,?,?,?,?,?)",
       (roll, b["name"].strip().title(), str(b.get("email", "")).strip(), str(b.get("phone", "")).strip(), str(b["branch"]).strip().upper(),
        str(b.get("section", "")).strip().upper(), str(b.get("year", "")).strip(), s, pw, status, time.time()))
    return {"ok": True, "status": status}


@route("POST", "/api/login")
def r_login(h, m, u):
    roll = str(h.body.get("roll", "")).strip()
    usr = q1("SELECT * FROM users WHERE roll=? COLLATE NOCASE", (roll,))
    need(usr and hmac.compare_digest(hash_pw(str(h.body.get("password", "")), usr["salt"])[1], usr["pw"]), "Wrong roll number or password.", 401)
    need(usr["status"] == "active", "Your account is waiting for approval by the Training & Placement cell." if usr["status"] == "pending" else "Your account is blocked.", 403)
    old = q("SELECT token FROM sessions WHERE user_id=?", (usr["id"],))
    if old and usr["role"] == "student":
        for reg in q("SELECT r.*, e.start_ts, e.duration_min, e.id eid FROM exam_regs r JOIN exams e ON e.id=r.exam_id WHERE r.user_id=? AND r.started IS NOT NULL AND r.finished IS NULL", (usr["id"],)):
            if time.time() < reg["start_ts"] + reg["duration_min"] * 60:
                add_violation(reg["eid"], usr["id"], "new-login", f"Logged in again from {h.ip} during the exam")
    ex("DELETE FROM sessions WHERE user_id=?", (usr["id"],))
    tok = secrets.token_urlsafe(32)
    ex("INSERT INTO sessions(token,user_id,created,last_seen,ip,ua) VALUES(?,?,?,?,?,?)", (tok, usr["id"], time.time(), time.time(), h.ip, h.headers.get("User-Agent", "")[:200]))
    h.set_cookie = f"vcp={tok}; Path=/; HttpOnly; SameSite=Lax; Max-Age=86400"
    if usr["role"] == "student": touch_activity(usr["id"])
    return {"ok": True, "user": pub_user(usr)}


@route("POST", "/api/logout", "any")
def r_logout(h, m, u):
    ex("DELETE FROM sessions WHERE token=?", (h.token,))
    h.set_cookie = "vcp=; Path=/; Max-Age=0"
    return {"ok": True}


@route("GET", "/api/me", "any")
def r_me(h, m, u):
    return {"user": pub_user(u)}


@route("POST", "/api/me/password", "any")
def r_pw(h, m, u):
    need(hmac.compare_digest(hash_pw(str(h.body.get("old", "")), u["salt"])[1], u["pw"]), "Current password is wrong.")
    need(len(str(h.body.get("new", ""))) >= 6, "New password must be at least 6 characters.")
    s, pw = hash_pw(h.body["new"])
    ex("UPDATE users SET salt=?, pw=? WHERE id=?", (s, pw, u["id"]))
    return {"ok": True}

# ---------------- practice
def my_status_map(uid):
    st = {}
    for r in q("SELECT problem_id, MAX(score) best, MAX(CASE WHEN verdict='AC' THEN 1 ELSE 0 END) solved, COUNT(*) n FROM submissions WHERE user_id=? AND exam_id IS NULL GROUP BY problem_id", (uid,)):
        st[r["problem_id"]] = {"solved": bool(r["solved"]), "best": r["best"], "attempts": r["n"]}
    return st


@route("GET", "/api/problems", "any")
def r_problems(h, m, u):
    st = my_status_map(u["id"])
    rows = q("SELECT id,title,topic,difficulty,points,practice,tier,subtopic FROM problems" + ("" if u["role"] == "admin" else " WHERE practice=1") + " ORDER BY CASE difficulty WHEN 'Easy' THEN 0 WHEN 'Medium' THEN 1 ELSE 2 END, id")
    for r in rows: r["status"] = st.get(r["id"])
    return {"problems": rows}


@route("GET", r"/api/problems/(\d+)", "any")
def r_problem(h, m, u):
    p = q1("SELECT * FROM problems WHERE id=?", (int(m[1]),))
    need(p and (p["practice"] or u["role"] == "admin"), "Problem not found.", 404)
    d = problem_public(p); d["tier"] = p.get("tier")
    if u["role"] == "student":
        ex("INSERT OR IGNORE INTO practice_opens(user_id,problem_id,first_ts) VALUES(?,?,?)", (u["id"], p["id"], time.time()))
    op = q1("SELECT first_ts FROM practice_opens WHERE user_id=? AND problem_id=?", (u["id"], p["id"]))
    ac = q1("SELECT MIN(created) t FROM submissions WHERE user_id=? AND problem_id=? AND exam_id IS NULL AND verdict='AC'", (u["id"], p["id"]))
    d["first_open"] = op["first_ts"] if op else None; d["solved_at"] = ac["t"] if ac else None
    last = q1("SELECT lang, code FROM submissions WHERE user_id=? AND problem_id=? AND exam_id IS NULL ORDER BY id DESC LIMIT 1", (u["id"], p["id"]))
    d["last"] = last
    return d


def get_tests(p): return json.loads(p["tests"] or "[]")


def check_exam_access(u, exam_id, pid):
    e = q1("SELECT * FROM exams WHERE id=?", (exam_id,))
    need(e, "Exam not found.", 404)
    reg = finalize_if_over(e, q1("SELECT * FROM exam_regs WHERE exam_id=? AND user_id=?", (exam_id, u["id"])))
    need(reg and reg["started"], "You have not started this exam.", 403)
    need(not reg["finished"], "Your exam has ended. No more submissions are accepted.", 403)
    need(time.time() <= exam_times(e)[1] + 15, "Exam time is over.", 403)
    need(any(int(x["id"]) == pid for x in exam_problem_list(e)), "This question is not part of the exam.", 403)
    return e, reg


@route("POST", "/api/run", "any")
def r_run(h, m, u):
    b = h.body; pid = int(b.get("problem_id", 0)); lang = b.get("lang")
    p = q1("SELECT * FROM problems WHERE id=?", (pid,)); need(p, "Problem not found.", 404)
    if b.get("exam_id"):
        e, _ = check_exam_access(u, int(b["exam_id"]), pid)
        need(lang in exam_settings(e)["languages"], "This language is not allowed in this exam.")
    else:
        need(p["practice"] or u["role"] == "admin", "Problem not found.", 404)
    rate_limit(u["id"], "run", 2)
    if b.get("custom") is not None:
        tests = [{"i": str(b["custom"])[:100000], "o": None}]
    else:
        tests = [t for t in get_tests(p) if t.get("s")]
    r = judge.judge(lang, b.get("code", ""), tests, p["time_limit"])
    for i, x in enumerate(r["results"]):
        x["input"] = tests[i]["i"]; x["expected"] = tests[i]["o"]
    touch_activity(u["id"])
    return r


@route("POST", "/api/submit", "any")
def r_submit(h, m, u):
    b = h.body; pid = int(b.get("problem_id", 0)); lang = b.get("lang"); code = b.get("code", "")
    p = q1("SELECT * FROM problems WHERE id=?", (pid,)); need(p, "Problem not found.", 404)
    exam_id = int(b["exam_id"]) if b.get("exam_id") else None
    marks = p["points"]; show = "tests"
    if exam_id:
        e, reg = check_exam_access(u, exam_id, pid)
        st = exam_settings(e)
        need(lang in st["languages"], "This language is not allowed in this exam.")
        marks = next((float(x.get("marks") or p["points"]) for x in exam_problem_list(e) if int(x["id"]) == pid), p["points"])
        show = st["show_results"]
    else:
        need(p["practice"] or u["role"] == "admin", "Problem not found.", 404)
    rate_limit(u["id"], "submit", 3)
    tests = get_tests(p)
    r = judge.judge(lang, code, tests, p["time_limit"])
    score = round(marks * r["passed"] / max(1, r["total"]), 2)
    ex("INSERT INTO submissions(user_id,problem_id,exam_id,lang,code,verdict,passed,total,score,max_ms,created) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
       (u["id"], pid, exam_id, lang, code[:100000], r["verdict"], r["passed"], r["total"], score, r.get("max_ms"), time.time()))
    touch_activity(u["id"])
    out = {"verdict": r["verdict"], "passed": r["passed"], "total": r["total"], "score": score, "marks": marks, "compile_error": r.get("compile_error")}
    if show == "tests":
        out["results"] = [{"v": x["v"], "ms": x["ms"], "sample": bool(tests[i].get("s")),
                           **({"input": tests[i]["i"], "expected": tests[i]["o"], "out": x["out"][:3000], "err": x["err"][:2000]} if tests[i].get("s") else {"err": x["err"][:600] if x["v"] == "RE" else ""})}
                          for i, x in enumerate(r["results"])]
    else:
        out = {"verdict": "SUBMITTED", "compile_error": r.get("compile_error"), "message": "Your code was submitted. Results will be published after the exam."}
    return out


@route("GET", "/api/my/dashboard", "any")
def r_mydash(h, m, u):
    st = my_status_map(u["id"])
    probs = {p["id"]: p for p in q("SELECT id,difficulty,topic,title FROM problems WHERE practice=1")}
    solved = [pid for pid, s in st.items() if s["solved"] and pid in probs]
    by = {"Easy": [0, 0], "Medium": [0, 0], "Hard": [0, 0]}
    for p in probs.values(): by[p["difficulty"]][1] += 1
    for pid in solved: by[probs[pid]["difficulty"]][0] += 1
    topics = {}
    for p in probs.values():
        t = topics.setdefault(p["topic"], [0, 0]); t[1] += 1
        if p["id"] in solved: t[0] += 1
    exams = []
    for e in q("SELECT * FROM exams ORDER BY start_ts DESC"):
        reg = q1("SELECT * FROM exam_regs WHERE exam_id=? AND user_id=?", (e["id"], u["id"]))
        if not reg: continue
        reg = finalize_if_over(e, reg)
        total = sum(float(x.get("marks") or 0) for x in exam_problem_list(e)) or 1
        best = best_by_problem(q("SELECT * FROM submissions WHERE exam_id=? AND user_id=?", (e["id"], u["id"])))
        sc = sum(b["score"] for b in best.values())
        visible = exam_settings(e)["show_results"] == "tests" or exam_status(e) == "ended"
        exams.append({"id": e["id"], "title": e["title"], "start_ts": e["start_ts"], "status": exam_status(e), "attended": bool(reg["started"]),
                      "score": round(sc, 2) if visible else None, "total": total, "violations": reg["violations"], "finish_reason": reg["finish_reason"]})
    days = [r["day"] for r in q("SELECT day FROM activity WHERE user_id=? AND day>=? ORDER BY day", (u["id"], today(time.time() - 29 * 86400)))]
    recent = q("SELECT s.id, s.problem_id, p.title, s.lang, s.verdict, s.passed, s.total, s.created, s.exam_id FROM submissions s JOIN problems p ON p.id=s.problem_id WHERE s.user_id=? AND s.exam_id IS NULL ORDER BY s.id DESC LIMIT 15", (u["id"],))
    nsub = q1("SELECT COUNT(*) n FROM submissions WHERE user_id=? AND exam_id IS NULL", (u["id"],))["n"]
    pts = sum((s["best"] or 0) for pid, s in st.items() if pid in probs)
    return {"solved": len(solved), "attempted": len([1 for p in st if p in probs]), "total_problems": len(probs), "by_level": by, "topics": topics, "exams": exams,
            "active_days": days, "recent": recent, "submissions": nsub, "points": round(pts, 1),
            "standing": next(({k: r[k] for k in ("rank", "credits", "practice_credits", "exam_credits", "readiness", "streak", "median_solve_min", "first_try", "tier1", "tier2", "tier3")}
                              for r in rankings_cached() if r["id"] == u["id"]), None), "students_ranked": len(rankings_cached())}

# ---------------- exams (student)
def exam_card(e, u):
    reg = q1("SELECT * FROM exam_regs WHERE exam_id=? AND user_id=?", (e["id"], u["id"]))
    reg = finalize_if_over(e, reg)
    st, en = exam_times(e); s = exam_settings(e)
    probs = exam_problem_list(e)
    now = time.time()
    can_reg = e["require_reg"] and not reg and now < (e["reg_deadline"] or en) and eligible(e, u)
    late_ok = now <= st + s["late_entry_min"] * 60
    can_start = exam_status(e) == "live" and eligible(e, u) and (reg or not e["require_reg"]) and not (reg and reg["finished"]) and (late_ok or (reg and reg["started"] and s["allow_resume"]))
    return {"id": e["id"], "title": e["title"], "description": e["description"], "start_ts": st, "end_ts": en, "duration_min": e["duration_min"],
            "status": exam_status(e), "questions": len(probs), "total_marks": sum(float(x.get("marks") or 0) for x in probs), "branches": e["branches"],
            "require_reg": bool(e["require_reg"]), "reg_deadline": e["reg_deadline"], "registered": bool(reg), "started": bool(reg and reg["started"]),
            "finished": bool(reg and reg["finished"]), "finish_reason": reg and reg["finish_reason"], "can_register": bool(can_reg), "can_start": bool(can_start),
            "eligible": eligible(e, u), "rules": {k: s[k] for k in ("max_violations", "fullscreen", "block_copy", "late_entry_min", "languages", "show_results", "mode", "webcam", "snap_interval", "single_screen", "noise", "face_check")},
            "late_closed": exam_status(e) == "live" and not late_ok and not (reg and reg["started"])}


@route("GET", "/api/exams", "any")
def r_exams(h, m, u):
    return {"exams": [exam_card(e, u) for e in q("SELECT * FROM exams ORDER BY start_ts DESC")], "server_time": time.time()}


@route("POST", r"/api/exams/(\d+)/register", "student")
def r_exreg(h, m, u):
    e = q1("SELECT * FROM exams WHERE id=?", (int(m[1]),)); need(e, "Exam not found.", 404)
    c = exam_card(e, u)
    need(c["eligible"], "This exam is not open to your branch.")
    need(not c["registered"], "You are already registered.")
    need(c["can_register"], "Registration for this exam is closed.")
    ex("INSERT INTO exam_regs(exam_id,user_id,registered,order_seed) VALUES(?,?,?,?)", (e["id"], u["id"], time.time(), random.randint(1, 10**9)))
    return {"ok": True}


def add_violation(exam_id, uid, typ, detail, counted=True):
    ex("INSERT INTO violations(exam_id,user_id,type,detail,ts,counted) VALUES(?,?,?,?,?,?)", (exam_id, uid, typ, str(detail)[:300], time.time(), 1 if counted else 0))
    if counted:
        ex("UPDATE exam_regs SET violations=violations+1 WHERE exam_id=? AND user_id=?", (exam_id, uid))
    reg = q1("SELECT * FROM exam_regs WHERE exam_id=? AND user_id=?", (exam_id, uid))
    e = q1("SELECT * FROM exams WHERE id=?", (exam_id,))
    if reg and e and not reg["finished"] and reg["violations"] >= exam_settings(e)["max_violations"]:
        ex("UPDATE exam_regs SET finished=?, finish_reason='malpractice' WHERE exam_id=? AND user_id=? AND finished IS NULL", (time.time(), exam_id, uid))
        return True
    return False


def exam_payload(e, reg, u):
    s = exam_settings(e); st, en = exam_times(e)
    plist = exam_problem_list(e)
    if s["shuffle"]:
        rnd = random.Random(reg["order_seed"] or u["id"]); plist = plist[:]; rnd.shuffle(plist)
    probs = []
    for x in plist:
        p = q1("SELECT * FROM problems WHERE id=?", (int(x["id"]),))
        if not p: continue
        d = problem_public(p); d["marks"] = float(x.get("marks") or p["points"])
        last = q1("SELECT lang, code, score, passed, total FROM submissions WHERE exam_id=? AND user_id=? AND problem_id=? ORDER BY id DESC LIMIT 1", (e["id"], u["id"], p["id"]))
        best = q1("SELECT MAX(score) s FROM submissions WHERE exam_id=? AND user_id=? AND problem_id=?", (e["id"], u["id"], p["id"]))
        d["last"] = {"lang": last["lang"], "code": last["code"]} if last else None
        d["best"] = best["s"] if (best and s["show_results"] == "tests") else None
        probs.append(d)
    return {"exam": {"id": e["id"], "title": e["title"], "end_ts": en, "start_ts": st, "rules": s}, "problems": probs,
            "violations": reg["violations"], "server_time": time.time(), "student": {"name": u["name"], "roll": u["roll"]}}


@route("POST", r"/api/exams/(\d+)/start", "student")
def r_exstart(h, m, u):
    e = q1("SELECT * FROM exams WHERE id=?", (int(m[1]),)); need(e, "Exam not found.", 404)
    c = exam_card(e, u)
    need(c["status"] == "live", "This exam is not live right now.")
    need(c["eligible"], "This exam is not open to your branch.")
    need(not c["finished"], "You have already finished this exam.")
    need(c["registered"] or not c["require_reg"], "You did not register for this exam.")
    need(c["can_start"], "Entry to this exam has closed (late entry window is over).")
    reg = q1("SELECT * FROM exam_regs WHERE exam_id=? AND user_id=?", (e["id"], u["id"]))
    if not reg:
        ex("INSERT INTO exam_regs(exam_id,user_id,registered,order_seed) VALUES(?,?,?,?)", (e["id"], u["id"], time.time(), random.randint(1, 10**9)))
        reg = q1("SELECT * FROM exam_regs WHERE exam_id=? AND user_id=?", (e["id"], u["id"]))
    if reg["started"]:
        need(exam_settings(e)["allow_resume"], "Re-entry is not allowed for this exam.")
        ended = add_violation(e["id"], u["id"], "resume", f"Re-entered the exam from {h.ip}")
        need(not ended, "Your exam was closed because of too many violations.", 403)
    else:
        ex("UPDATE exam_regs SET started=?, ip=?, last_hb=? WHERE exam_id=? AND user_id=?", (time.time(), h.ip, time.time(), e["id"], u["id"]))
    reg = q1("SELECT * FROM exam_regs WHERE exam_id=? AND user_id=?", (e["id"], u["id"]))
    touch_activity(u["id"])
    return exam_payload(e, reg, u)


@route("POST", r"/api/exams/(\d+)/violation", "student")
def r_exvio(h, m, u):
    e = q1("SELECT * FROM exams WHERE id=?", (int(m[1]),)); need(e, "Exam not found.", 404)
    reg = q1("SELECT * FROM exam_regs WHERE exam_id=? AND user_id=?", (e["id"], u["id"]))
    need(reg and reg["started"] and not reg["finished"], "No active attempt.")
    typ = str(h.body.get("type", "other"))[:40]
    ended = add_violation(e["id"], u["id"], typ, h.body.get("detail", ""), counted=typ not in ("info",))
    reg = q1("SELECT * FROM exam_regs WHERE exam_id=? AND user_id=?", (e["id"], u["id"]))
    return {"violations": reg["violations"], "max": exam_settings(e)["max_violations"], "ended": bool(reg["finished"])}


@route("POST", r"/api/exams/(\d+)/heartbeat", "student")
def r_exhb(h, m, u):
    e = q1("SELECT * FROM exams WHERE id=?", (int(m[1]),)); need(e, "Exam not found.", 404)
    reg = finalize_if_over(e, q1("SELECT * FROM exam_regs WHERE exam_id=? AND user_id=?", (e["id"], u["id"])))
    need(reg, "Not registered.")
    if reg["started"] and not reg["finished"]:
        ex("UPDATE exam_regs SET last_hb=? WHERE exam_id=? AND user_id=?", (time.time(), e["id"], u["id"]))
        if reg["ip"] and reg["ip"] != h.ip:
            add_violation(e["id"], u["id"], "ip-change", f"Network address changed from {reg['ip']} to {h.ip}")
            ex("UPDATE exam_regs SET ip=? WHERE exam_id=? AND user_id=?", (h.ip, e["id"], u["id"]))
    return {"finished": bool(reg["finished"]), "reason": reg["finish_reason"], "violations": reg["violations"], "server_time": time.time(), "end_ts": exam_times(e)[1]}


@route("POST", r"/api/exams/(\d+)/finish", "student")
def r_exfin(h, m, u):
    e = q1("SELECT * FROM exams WHERE id=?", (int(m[1]),)); need(e, "Exam not found.", 404)
    ex("UPDATE exam_regs SET finished=?, finish_reason=? WHERE exam_id=? AND user_id=? AND finished IS NULL AND started IS NOT NULL",
       (time.time(), "submitted" if h.body.get("reason") != "time" else "time-over", e["id"], u["id"]))
    return r_exresult(h, m, u)


@route("GET", r"/api/exams/(\d+)/result", "student")
def r_exresult(h, m, u):
    e = q1("SELECT * FROM exams WHERE id=?", (int(m[1]),)); need(e, "Exam not found.", 404)
    reg = finalize_if_over(e, q1("SELECT * FROM exam_regs WHERE exam_id=? AND user_id=?", (e["id"], u["id"])))
    need(reg, "Not registered.")
    s = exam_settings(e)
    visible = s["show_results"] == "tests" or exam_status(e) == "ended"
    best = best_by_problem(q("SELECT * FROM submissions WHERE exam_id=? AND user_id=?", (e["id"], u["id"])))
    rows = []
    for x in exam_problem_list(e):
        p = q1("SELECT title FROM problems WHERE id=?", (int(x["id"]),)); b = best.get(int(x["id"]))
        rows.append({"title": p["title"] if p else "?", "marks": float(x.get("marks") or 0), "score": (b["score"] if b else 0) if visible else None,
                     "passed": b["passed"] if b and visible else None, "total": b["total"] if b and visible else None, "attempted": bool(b)})
    events = q("SELECT type, detail, ts, counted FROM violations WHERE exam_id=? AND user_id=? ORDER BY ts", (e["id"], u["id"]))
    return {"title": e["title"], "finished": bool(reg["finished"]), "reason": reg["finish_reason"], "violations": reg["violations"], "visible": visible, "events": events,
            "student": {"name": u["name"], "roll": u["roll"], "branch": u["branch"]}, "max_violations": s["max_violations"],
            "score": round(sum(r["score"] or 0 for r in rows), 2) if visible else None, "total": sum(r["marks"] for r in rows), "rows": rows}

# ---------------- admin: problems
@route("GET", "/api/admin/problems", "admin")
def r_aprobs(h, m, u):
    rows = q("SELECT id,title,topic,difficulty,points,time_limit,practice,n_tests,n_samples,tier,subtopic,created FROM problems ORDER BY id DESC")
    stats = {r["problem_id"]: r for r in q("SELECT problem_id, COUNT(DISTINCT user_id) users, COUNT(DISTINCT CASE WHEN verdict='AC' THEN user_id END) solved, COUNT(*) subs FROM submissions GROUP BY problem_id")}
    for r in rows:
        r["tests"] = r.pop("n_tests") or 0; r["samples"] = r.pop("n_samples") or 0
        s = stats.get(r["id"], {}); r["users"] = s.get("users", 0); r["solved"] = s.get("solved", 0); r["subs"] = s.get("subs", 0)
    return {"problems": rows}


@route("GET", r"/api/admin/problems/(\d+)", "admin")
def r_aprob(h, m, u):
    p = q1("SELECT * FROM problems WHERE id=?", (int(m[1]),)); need(p, "Not found", 404)
    p["tests"] = json.loads(p["tests"] or "[]"); p["meta"] = json.loads(p.get("meta") or "{}") or {}; return p


def validate_problem(b):
    need(str(b.get("title", "")).strip(), "Title is required.")
    need(str(b.get("statement", "")).strip(), "Problem statement is required.")
    t = b.get("tests") or []
    need(len(t) >= 1, "Add at least one test case.")
    need(any(x.get("s") for x in t), "Mark at least one test case as a sample.")
    need(any(not x.get("s") for x in t), "Add at least one hidden test case.")
    need(all(str(x.get("o", "")).strip() != "" for x in t), "Every test case needs an expected output.")


@route("POST", "/api/admin/problems", "admin")
def r_aprob_new(h, m, u):
    validate_problem(h.body); return {"id": save_problem(h.body, u["id"])}


@route("PUT", r"/api/admin/problems/(\d+)", "admin")
def r_aprob_upd(h, m, u):
    validate_problem(h.body); need(q1("SELECT id FROM problems WHERE id=?", (int(m[1]),)), "Not found", 404)
    return {"id": save_problem(h.body, u["id"], int(m[1]))}


@route("DELETE", r"/api/admin/problems/(\d+)", "admin")
def r_aprob_del(h, m, u):
    pid = int(m[1])
    used = [e["title"] for e in q("SELECT title, problems FROM exams") if any(int(x["id"]) == pid for x in json.loads(e["problems"] or "[]"))]
    need(not used, "This question is used in exam(s): " + ", ".join(used) + ". Remove it from those exams first, or hide it from practice instead.")
    ex("DELETE FROM problems WHERE id=?", (pid,)); return {"ok": True}


@route("POST", "/api/admin/problems/import", "admin")
def r_aprob_import(h, m, u):
    items = h.body.get("problems"); need(isinstance(items, list) and items, "Paste a JSON array of problems.")
    n, errs = 0, []
    for i, p in enumerate(items):
        try: validate_problem(p); save_problem(p, u["id"]); n += 1
        except ApiError as e: errs.append(f"#{i + 1} {p.get('title', '')}: {e.msg}")
    return {"imported": n, "errors": errs}


@route("POST", "/api/admin/generate-outputs", "admin")
def r_gen(h, m, u):
    b = h.body; inputs = b.get("inputs") or []
    r = judge.judge(b.get("lang"), b.get("code", ""), [{"i": i, "o": None} for i in inputs], float(b.get("time_limit") or 2) * 2, stop_on_tle=1)
    if r["verdict"] == "CE": return {"error": "Compilation error:\n" + r["compile_error"]}
    bad = [i + 1 for i, x in enumerate(r["results"]) if x["v"] != "OK"]
    if bad: return {"error": f"Reference solution failed on test(s) {bad}: " + "; ".join((r['results'][i - 1]['v'] + ' ' + r['results'][i - 1]['err'][:200]) for i in bad[:2])}
    return {"outputs": [judge.norm(x["out"]) for x in r["results"]]}

# ---------------- admin: exams
def validate_exam(b):
    need(str(b.get("title", "")).strip(), "Exam title is required.")
    need(b.get("start_ts"), "Choose the exam start date and time.")
    need(5 <= int(b.get("duration_min") or 0) <= 600, "Duration must be between 5 and 600 minutes.")
    ps = b.get("problems") or []
    need(ps, "Select at least one question.")
    for x in ps: need(q1("SELECT id FROM problems WHERE id=?", (int(x["id"]),)), f"Question {x['id']} does not exist.")


def exam_row(b, u):
    st = dict(b.get("settings") or {})
    st["languages"] = [l for l in st.get("languages", list(judge.LANGS)) if l in judge.LANGS] or list(judge.LANGS)
    st["max_violations"] = max(1, min(20, int(st.get("max_violations", 3))))
    probs = [{"id": int(x["id"]), "marks": float(x.get("marks") or q1("SELECT points FROM problems WHERE id=?", (int(x["id"]),))["points"])} for x in b["problems"]]
    return (b["title"].strip(), b.get("description", ""), float(b["start_ts"]), int(b["duration_min"]), str(b.get("branches", "")).upper(), json.dumps(probs), json.dumps(st),
            1 if b.get("require_reg", True) else 0, float(b["reg_deadline"]) if b.get("reg_deadline") else None)


@route("GET", "/api/admin/exams", "admin")
def r_aexams(h, m, u):
    out = []
    for e in q("SELECT * FROM exams ORDER BY start_ts DESC"):
        c = q1("SELECT COUNT(*) reg, SUM(started IS NOT NULL) att, SUM(finished IS NOT NULL) fin FROM exam_regs WHERE exam_id=?", (e["id"],))
        st, en = exam_times(e)
        out.append({**{k: e[k] for k in ("id", "title", "description", "start_ts", "duration_min", "branches", "require_reg", "reg_deadline")},
                    "problems": exam_problem_list(e), "settings": exam_settings(e), "end_ts": en, "status": exam_status(e),
                    "registered": c["reg"] or 0, "attended": c["att"] or 0, "finished": c["fin"] or 0})
    return {"exams": out}


@route("POST", "/api/admin/exams", "admin")
def r_aexam_new(h, m, u):
    validate_exam(h.body)
    return {"id": ex("INSERT INTO exams(title,description,start_ts,duration_min,branches,problems,settings,require_reg,reg_deadline,created_by,created) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                     exam_row(h.body, u) + (u["id"], time.time()))}


@route("PUT", r"/api/admin/exams/(\d+)", "admin")
def r_aexam_upd(h, m, u):
    validate_exam(h.body)
    ex("UPDATE exams SET title=?,description=?,start_ts=?,duration_min=?,branches=?,problems=?,settings=?,require_reg=?,reg_deadline=? WHERE id=?", exam_row(h.body, u) + (int(m[1]),))
    return {"ok": True}


@route("DELETE", r"/api/admin/exams/(\d+)", "admin")
def r_aexam_del(h, m, u):
    eid = int(m[1])
    ex("DELETE FROM violations WHERE exam_id=?", (eid,)); ex("DELETE FROM submissions WHERE exam_id=?", (eid,)); ex("DELETE FROM exams WHERE id=?", (eid,))
    return {"ok": True}


def exam_report(eid):
    e = q1("SELECT * FROM exams WHERE id=?", (eid,)); need(e, "Exam not found.", 404)
    plist = exam_problem_list(e)
    titles = {p["id"]: p["title"] for p in q("SELECT id,title FROM problems")}
    st, en = exam_times(e)
    total_marks = sum(float(x["marks"]) for x in plist)
    regs = {r["user_id"]: r for r in q("SELECT * FROM exam_regs WHERE exam_id=?", (eid,))}
    users = q("SELECT * FROM users WHERE role='student' AND status!='blocked'")
    elig = [x for x in users if eligible(e, x)]
    subs = q("SELECT * FROM submissions WHERE exam_id=?", (eid,))
    by_user = {}
    for s in subs: by_user.setdefault(s["user_id"], []).append(s)
    rows = []
    for usr in elig if not e["require_reg"] else [x for x in users if x["id"] in regs]:
        reg = finalize_if_over(e, regs.get(usr["id"])) if regs.get(usr["id"]) else None
        best = best_by_problem(by_user.get(usr["id"], []))
        per = []
        for x in plist:
            b = best.get(int(x["id"]))
            per.append({"pid": int(x["id"]), "score": b["score"] if b else 0, "passed": b["passed"] if b else 0, "total": b["total"] if b else 0,
                        "lang": b["lang"] if b else "", "sub_id": b["id"] if b else None, "attempts": len([s for s in by_user.get(usr["id"], []) if s["problem_id"] == int(x["id"])])})
        score = round(sum(p["score"] for p in per), 2)
        last_gain = max([b["created"] for b in best.values() if b["score"] > 0] or [0])
        status = "Absent" if not reg or not reg["started"] else ("Finished" if reg["finished"] else "In progress")
        rows.append({"user_id": usr["id"], "roll": usr["roll"], "name": usr["name"], "branch": usr["branch"], "section": usr["section"], "status": status,
                     "registered": bool(reg), "started": reg["started"] if reg else None, "finished": reg["finished"] if reg else None,
                     "finish_reason": reg["finish_reason"] if reg else None, "violations": reg["violations"] if reg else 0,
                     "online": bool(reg and reg["last_hb"] and time.time() - reg["last_hb"] < 70 and not reg["finished"]),
                     "score": score, "percent": round(100 * score / total_marks, 1) if total_marks else 0, "per": per,
                     "time_used_min": round(((last_gain or (reg and reg["started"]) or 0) - (reg["started"] if reg and reg["started"] else 0)) / 60, 1) if reg and reg["started"] and last_gain else None,
                     "submissions": len(by_user.get(usr["id"], []))})
    attended = [r for r in rows if r["status"] != "Absent"]
    attended.sort(key=lambda r: (-r["score"], r["time_used_min"] if r["time_used_min"] is not None else 1e9, r["violations"]))
    for i, r in enumerate(attended): r["rank"] = i + 1
    rows.sort(key=lambda r: (r.get("rank") or 10**6, r["roll"]))
    return e, plist, titles, rows, total_marks


@route("GET", r"/api/admin/exams/(\d+)/report", "admin")
def r_areport(h, m, u):
    e, plist, titles, rows, tm = exam_report(int(m[1]))
    att = [r for r in rows if r["status"] != "Absent"]
    s = exam_settings(e)
    return {"exam": {"id": e["id"], "title": e["title"], "start_ts": e["start_ts"], "end_ts": exam_times(e)[1], "status": exam_status(e), "settings": s, "branches": e["branches"]},
            "questions": [{"id": int(x["id"]), "title": titles.get(int(x["id"]), "?"), "marks": x["marks"]} for x in plist], "rows": rows, "total_marks": tm,
            "summary": {"registered": sum(1 for r in rows if r["registered"]), "attended": len(att), "absent": len(rows) - len(att),
                        "avg": round(sum(r["score"] for r in att) / len(att), 2) if att else 0, "max": max([r["score"] for r in att] or [0]),
                        "flagged": sum(1 for r in att if r["violations"] >= max(1, s["max_violations"] - 1) or r["finish_reason"] in ("violations", "malpractice")),
                        "online": sum(1 for r in rows if r["online"])}}


@route("GET", r"/api/admin/exams/(\d+)/violations", "admin")
def r_avio(h, m, u):
    return {"violations": q("SELECT v.*, u.roll, u.name, u.branch FROM violations v JOIN users u ON u.id=v.user_id WHERE v.exam_id=? ORDER BY v.ts DESC", (int(m[1]),))}


KW = set("""auto break case char const continue default do double else enum extern float for goto if int long register return short signed sizeof static struct switch
typedef union unsigned void volatile while class public private protected new delete this try catch throw using namespace include define bool true false string vector map
set import def lambda in is not and or elif pass with as from print range len input self None True False boolean final static void String System out println Scanner
nextInt main cin cout endl printf scanf std""".split())
TOK = re.compile(r"[A-Za-z_]\w*|\d+|==|!=|<=|>=|&&|\|\||\+\+|--|[^\sA-Za-z_\d]")


def tokens(code, lang):
    code = re.sub(r"/\*.*?\*/", " ", code, flags=re.S)
    code = re.sub(r"//[^\n]*", " ", code) if lang != "python" else re.sub(r"#[^\n]*", " ", code)
    code = re.sub(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'', ' S ', code)
    return ["v" if (t[0].isalpha() or t[0] == "_") and t not in KW else "n" if t.isdigit() else t for t in TOK.findall(code)]


@route("GET", r"/api/admin/exams/(\d+)/similarity", "admin")
def r_asim(h, m, u):
    eid = int(m[1]); e = q1("SELECT * FROM exams WHERE id=?", (eid,)); need(e, "Exam not found.", 404)
    th = float(parse_qs(urlparse(h.path).query).get("threshold", ["0.85"])[0])
    users = {x["id"]: x for x in q("SELECT id, roll, name, branch FROM users")}
    out = []
    for x in exam_problem_list(e):
        pid = int(x["id"])
        best = {}
        for s in q("SELECT * FROM submissions WHERE exam_id=? AND problem_id=? ORDER BY score DESC, id DESC", (eid, pid)):
            best.setdefault(s["user_id"], s)
        toks = {uid: (s, tokens(s["code"], s["lang"])) for uid, s in best.items() if s["score"] > 0}
        ids = [i for i in toks if len(toks[i][1]) >= 30]
        title = (q1("SELECT title FROM problems WHERE id=?", (pid,)) or {}).get("title", "?")
        for i in range(len(ids)):
            for j in range(i + 1, len(ids)):
                a, b = toks[ids[i]], toks[ids[j]]
                if a[0]["lang"] != b[0]["lang"]: continue
                sm = difflib.SequenceMatcher(None, a[1], b[1], autojunk=False)
                if sm.real_quick_ratio() < th or sm.quick_ratio() < th: continue
                r = sm.ratio()
                if r >= th:
                    out.append({"problem": title, "similarity": round(r * 100, 1), "lang": a[0]["lang"],
                                "a": {**users[ids[i]], "sub_id": a[0]["id"]}, "b": {**users[ids[j]], "sub_id": b[0]["id"]}})
    out.sort(key=lambda r: -r["similarity"])
    return {"pairs": out, "threshold": th}


@route("POST", r"/api/admin/exams/(\d+)/reset/(\d+)", "admin")
def r_areset(h, m, u):
    eid, uid = int(m[1]), int(m[2]); mode = h.body.get("mode", "reopen")
    if mode == "reopen":
        ex("UPDATE exam_regs SET finished=NULL, finish_reason=NULL WHERE exam_id=? AND user_id=?", (eid, uid))
        add_violation(eid, uid, "info", "Attempt re-opened by trainer", counted=False)
    elif mode == "fresh":
        ex("DELETE FROM submissions WHERE exam_id=? AND user_id=?", (eid, uid)); ex("DELETE FROM violations WHERE exam_id=? AND user_id=?", (eid, uid))
        ex("UPDATE exam_regs SET started=NULL, finished=NULL, finish_reason=NULL, violations=0 WHERE exam_id=? AND user_id=?", (eid, uid))
    elif mode == "end":
        ex("UPDATE exam_regs SET finished=?, finish_reason='ended-by-trainer' WHERE exam_id=? AND user_id=? AND finished IS NULL", (time.time(), eid, uid))
    elif mode == "register":
        ex("INSERT OR IGNORE INTO exam_regs(exam_id,user_id,registered,order_seed) VALUES(?,?,?,?)", (eid, uid, time.time(), random.randint(1, 10**9)))
    return {"ok": True}


@route("GET", r"/api/admin/submissions/(\d+)", "admin")
def r_asub(h, m, u):
    s = q1("SELECT s.*, u.roll, u.name, p.title FROM submissions s JOIN users u ON u.id=s.user_id JOIN problems p ON p.id=s.problem_id WHERE s.id=?", (int(m[1]),))
    need(s, "Not found", 404); return s


@route("GET", r"/api/admin/students/(\d+)", "admin")
def r_astudent(h, m, u):
    uid = int(m[1]); usr = q1("SELECT * FROM users WHERE id=?", (uid,)); need(usr, "Not found", 404)
    subs = q("SELECT s.id, s.problem_id, p.title, p.difficulty, s.lang, s.verdict, s.passed, s.total, s.score, s.created, s.exam_id FROM submissions s JOIN problems p ON p.id=s.problem_id WHERE s.user_id=? ORDER BY s.id DESC LIMIT 200", (uid,))
    exams = []
    for e in q("SELECT * FROM exams ORDER BY start_ts DESC"):
        if not eligible(e, usr) and not q1("SELECT 1 FROM exam_regs WHERE exam_id=? AND user_id=?", (e["id"], uid)): continue
        _, plist, _, rows, tm = exam_report(e["id"])
        r = next((x for x in rows if x["user_id"] == uid), None)
        exams.append({"id": e["id"], "title": e["title"], "start_ts": e["start_ts"], "status": exam_status(e), "registered": bool(r and r["registered"]),
                      "attended": bool(r and r["status"] != "Absent"), "score": r["score"] if r else 0, "total": tm, "rank": r.get("rank") if r else None,
                      "violations": r["violations"] if r else 0})
    days = q("SELECT day, actions FROM activity WHERE user_id=? ORDER BY day DESC LIMIT 60", (uid,))
    hints = q("SELECT h.problem_id, p.title, COUNT(*) used, MAX(h.ts) last, EXISTS(SELECT 1 FROM submissions s WHERE s.user_id=h.user_id AND s.problem_id=h.problem_id AND s.verdict='AC') solved FROM hint_uses h JOIN problems p ON p.id=h.problem_id WHERE h.user_id=? GROUP BY h.problem_id ORDER BY last DESC", (uid,))
    return {"user": pub_user(usr), "submissions": subs, "exams": exams, "activity": days, "hints": hints}

# ---------------- admin: students
def student_rows(branch=""):
    st = {r["user_id"]: r for r in q("SELECT user_id, COUNT(*) subs, COUNT(DISTINCT problem_id) att, COUNT(DISTINCT CASE WHEN verdict='AC' THEN problem_id END) solved, MAX(created) last FROM submissions WHERE exam_id IS NULL GROUP BY user_id")}
    act = {r["user_id"]: r["d"] for r in q("SELECT user_id, COUNT(*) d FROM activity WHERE day>=? GROUP BY user_id", (today(time.time() - 29 * 86400),))}
    ex_ = {r["user_id"]: r for r in q("SELECT user_id, COUNT(*) reg, SUM(started IS NOT NULL) att FROM exam_regs GROUP BY user_id")}
    rows = []
    for usr in q("SELECT * FROM users WHERE role='student' ORDER BY branch, roll"):
        if branch and (usr["branch"] or "") != branch: continue
        s = st.get(usr["id"], {}); e = ex_.get(usr["id"], {})
        rows.append({**pub_user(usr), "practice_solved": s.get("solved", 0), "practice_attempted": s.get("att", 0), "practice_subs": s.get("subs", 0),
                     "last_practice": s.get("last"), "active_days_30": act.get(usr["id"], 0), "exams_registered": e.get("reg", 0), "exams_attended": e.get("att") or 0})
    return rows


@route("GET", "/api/admin/students", "admin")
def r_astudents(h, m, u):
    return {"students": student_rows(), "branches": sorted({r["branch"] or "" for r in q("SELECT branch FROM users WHERE role='student'")})}


@route("PUT", r"/api/admin/students/(\d+)", "admin")
def r_astudent_upd(h, m, u):
    uid = int(m[1]); b = h.body
    usr = q1("SELECT * FROM users WHERE id=? AND role='student'", (uid,)); need(usr, "Student not found", 404)
    if b.get("status") in ("active", "pending", "blocked"): ex("UPDATE users SET status=? WHERE id=?", (b["status"], uid))
    if b.get("password"):
        need(len(b["password"]) >= 6, "Password must be at least 6 characters."); s, pw = hash_pw(b["password"]); ex("UPDATE users SET salt=?, pw=? WHERE id=?", (s, pw, uid))
        ex("DELETE FROM sessions WHERE user_id=?", (uid,))
    for k in ("name", "branch", "section", "year", "email", "phone"):
        if k in b and b[k] is not None: ex(f"UPDATE users SET {k}=? WHERE id=?", (str(b[k]).strip().upper() if k in ("branch", "section") else str(b[k]).strip(), uid))
    return {"ok": True}


@route("DELETE", r"/api/admin/students/(\d+)", "admin")
def r_astudent_del(h, m, u):
    ex("DELETE FROM users WHERE id=? AND role='student'", (int(m[1]),)); return {"ok": True}


@route("POST", "/api/admin/students/import", "admin")
def r_astudent_import(h, m, u):
    text = h.body.get("csv", ""); need(text.strip(), "Paste CSV rows.")
    rd = csv.DictReader(io.StringIO(text.strip()))
    rd.fieldnames = [f.strip().lower() for f in (rd.fieldnames or [])]
    need("roll" in rd.fieldnames and "name" in rd.fieldnames, "CSV must have at least the columns: roll,name (optional: branch,section,year,email,phone,password)")
    n, skipped = 0, []
    for row in rd:
        roll = (row.get("roll") or "").strip().upper()
        if not roll or not (row.get("name") or "").strip(): continue
        if q1("SELECT id FROM users WHERE roll=?", (roll,)): skipped.append(roll); continue
        s, pw = hash_pw((row.get("password") or "").strip() or roll)
        ex("INSERT INTO users(role,roll,name,email,phone,branch,section,year,salt,pw,status,created) VALUES('student',?,?,?,?,?,?,?,?,?,'active',?)",
           (roll, row["name"].strip().title(), (row.get("email") or "").strip(), (row.get("phone") or "").strip(), (row.get("branch") or "").strip().upper(),
            (row.get("section") or "").strip().upper(), (row.get("year") or "").strip(), s, pw, time.time()))
        n += 1
    return {"imported": n, "skipped": skipped}

# ---------------- admin: dashboard & attendance
@route("GET", "/api/admin/dashboard", "admin")
def r_adash(h, m, u):
    now = time.time()
    students = q("SELECT id, branch, status FROM users WHERE role='student'")
    branches = {}
    for s in students: branches[s["branch"] or "-"] = branches.get(s["branch"] or "-", 0) + 1
    days = [today(now - i * 86400) for i in range(13, -1, -1)]
    act = {r["day"]: r["n"] for r in q("SELECT a.day, COUNT(DISTINCT a.user_id) n FROM activity a JOIN users u ON u.id=a.user_id WHERE u.role='student' AND a.day>=? GROUP BY a.day", (days[0],))}
    subs_d = {}
    for r in q("SELECT s.created FROM submissions s JOIN users u ON u.id=s.user_id WHERE u.role='student' AND s.created>=?", (now - 14 * 86400,)):
        d = today(r["created"]); subs_d[d] = subs_d.get(d, 0) + 1
    top = q("""SELECT u.id, u.roll, u.name, u.branch, COUNT(DISTINCT CASE WHEN s.verdict='AC' THEN s.problem_id END) solved, COUNT(*) subs
               FROM submissions s JOIN users u ON u.id=s.user_id WHERE s.exam_id IS NULL AND u.role='student' GROUP BY u.id ORDER BY solved DESC, subs ASC LIMIT 10""")
    exams = []
    for e in q("SELECT * FROM exams ORDER BY start_ts DESC LIMIT 6"):
        _, _, _, rows, tm = exam_report(e["id"])
        att = [r for r in rows if r["status"] != "Absent"]
        exams.append({"id": e["id"], "title": e["title"], "start_ts": e["start_ts"], "status": exam_status(e), "registered": sum(1 for r in rows if r["registered"]),
                      "attended": len(att), "avg_pct": round(sum(r["percent"] for r in att) / len(att), 1) if att else 0})
    weekly = q1("SELECT COUNT(DISTINCT a.user_id) n FROM activity a JOIN users u ON u.id=a.user_id WHERE u.role='student' AND a.day>=?", (today(now - 6 * 86400),))["n"]
    mal = q("""SELECT r.exam_id, r.user_id, r.finished, r.violations, u.roll, u.name, u.branch, e.title FROM exam_regs r JOIN users u ON u.id=r.user_id
               JOIN exams e ON e.id=r.exam_id WHERE r.finish_reason IN ('malpractice','violations') AND r.finished>=? ORDER BY r.finished DESC""", (now - 30 * 86400,))
    for m_ in mal[:15]:
        m_["types"] = [x["type"] for x in q("SELECT type, COUNT(*) n FROM violations WHERE exam_id=? AND user_id=? AND counted=1 GROUP BY type ORDER BY n DESC", (m_["exam_id"], m_["user_id"]))]
    warned = q1("SELECT COUNT(DISTINCT exam_id || '-' || user_id) n FROM violations WHERE counted=1 AND ts>=?", (now - 30 * 86400,))["n"]
    return {"malpractice": mal[:15], "malpractice_count": len(mal), "warned_30": warned,
            "students": len(students), "pending": sum(1 for s in students if s["status"] == "pending"), "branches": branches,
            "problems": q1("SELECT COUNT(*) n FROM problems")["n"], "exams_total": q1("SELECT COUNT(*) n FROM exams")["n"],
            "live": [x for x in exams if x["status"] == "live"], "upcoming": q1("SELECT COUNT(*) n FROM exams WHERE start_ts>?", (now,))["n"],
            "active_week": weekly, "subs_today": subs_d.get(today(now), 0), "activity": [{"day": d, "active": act.get(d, 0), "subs": subs_d.get(d, 0)} for d in days],
            "top": top, "exams": exams}


@route("GET", "/api/admin/attendance", "admin")
def r_aatt(h, m, u):
    exams = q("SELECT * FROM exams WHERE start_ts<=? ORDER BY start_ts", (time.time(),))
    students = q("SELECT * FROM users WHERE role='student' AND status!='blocked' ORDER BY branch, roll")
    regs = {}
    for r in q("SELECT exam_id, user_id, started FROM exam_regs"): regs[(r["exam_id"], r["user_id"])] = r
    act = {r["user_id"]: r["d"] for r in q("SELECT user_id, COUNT(*) d FROM activity WHERE day>=? GROUP BY user_id", (today(time.time() - 29 * 86400),))}
    rows = []
    for s in students:
        marks = []
        for e in exams:
            r = regs.get((e["id"], s["id"]))
            if not eligible(e, s) and not r: marks.append("-")
            elif r and r["started"]: marks.append("P")
            elif r or not e["require_reg"]: marks.append("A")
            else: marks.append("NR")
        held = sum(1 for x in marks if x in ("P", "A")); present = marks.count("P")
        rows.append({"id": s["id"], "roll": s["roll"], "name": s["name"], "branch": s["branch"], "marks": marks, "present": present, "held": held,
                     "pct": round(100 * present / held, 1) if held else None, "practice_days_30": act.get(s["id"], 0)})
    return {"exams": [{"id": e["id"], "title": e["title"], "start_ts": e["start_ts"]} for e in exams], "rows": rows}


AI_KEYS = ("ai_provider", "ai_model", "ai_base_url", "ai_api_key")


def ai_cfg(): return {k: setting(k, "") for k in AI_KEYS}


@route("GET", "/api/admin/settings", "admin")
def r_aset(h, m, u):
    c = ai_cfg(); k = c.get("ai_api_key") or ""
    c["ai_api_key"] = ("•" * 8 + k[-4:]) if k else ""
    return {k_: setting(k_) for k_ in ("college", "department", "topics", "auto_approve", "registration_open", "practice_block_copy", "home_link_manual") + tuple(MAINTAINER)} | {"tools": judge.tool_versions(), "home_link": public_link()} | c


@route("PUT", "/api/admin/settings", "admin")
def r_aset_put(h, m, u):
    for k in ("college", "department", "topics", "auto_approve", "registration_open", "practice_block_copy", "ai_provider", "ai_model", "ai_base_url", "home_link_manual") + tuple(MAINTAINER):
        if k in h.body: set_setting(k, h.body[k])
    if h.body.get("ai_api_key") and not str(h.body["ai_api_key"]).startswith("•"): set_setting("ai_api_key", str(h.body["ai_api_key"]).strip())
    if h.body.get("ai_api_key") == "": set_setting("ai_api_key", "")
    return {"ok": True}


# ---------------- proctoring snapshots
@route("POST", r"/api/exams/(\d+)/snapshot", "student")
def r_snap(h, m, u):
    eid = int(m[1]); e = q1("SELECT * FROM exams WHERE id=?", (eid,)); need(e, "Exam not found.", 404)
    reg = q1("SELECT * FROM exam_regs WHERE exam_id=? AND user_id=?", (eid, u["id"]))
    kind = str(h.body.get("kind", "periodic"))[:12]
    need(reg and (reg["started"] or kind == "id") and not reg["finished"], "No active attempt.")
    img = str(h.body.get("image", ""))
    need(img.startswith("data:image/jpeg;base64,"), "Bad image.")
    raw = base64.b64decode(img.split(",", 1)[1] + "==", validate=False)
    need(len(raw) <= 400_000 and raw[:2] == b"\xff\xd8", "Bad image.")
    if kind == "periodic":
        last = q1("SELECT MAX(ts) t FROM snapshots WHERE exam_id=? AND user_id=? AND kind='periodic'", (eid, u["id"]))
        need(not last["t"] or time.time() - last["t"] >= 8, "Too many snapshots.", 429)
    d = os.path.join(SNAP_DIR, f"e{eid}", f"u{u['id']}"); os.makedirs(d, exist_ok=True)
    fn = os.path.join(d, f"{int(time.time() * 1000)}_{kind}.jpg")
    with open(fn, "wb") as f: f.write(raw)
    ex("INSERT INTO snapshots(exam_id,user_id,ts,kind,path,note) VALUES(?,?,?,?,?,?)", (eid, u["id"], time.time(), kind, os.path.relpath(fn, SNAP_DIR), str(h.body.get("note", ""))[:200]))
    return {"ok": True}


@route("GET", r"/api/admin/snapshots/(\d+)/(\d+)", "admin")
def r_asnaps(h, m, u):
    return {"snapshots": q("SELECT id, ts, kind, note FROM snapshots WHERE exam_id=? AND user_id=? ORDER BY ts", (int(m[1]), int(m[2])))}


@route("GET", r"/api/admin/snapfile/(\d+)", "admin")
def r_asnapfile(h, m, u):
    r = q1("SELECT path FROM snapshots WHERE id=?", (int(m[1]),)); need(r, "Not found", 404)
    fp = os.path.normpath(os.path.join(SNAP_DIR, r["path"]))
    need(fp.startswith(os.path.normpath(SNAP_DIR)) and os.path.isfile(fp), "Not found", 404)
    with open(fp, "rb") as f: return ("snap", f.read(), "image/jpeg")


@route("GET", r"/api/admin/exams/(\d+)/malpractice", "admin")
def r_amal(h, m, u):
    eid = int(m[1]); e = q1("SELECT * FROM exams WHERE id=?", (eid,)); need(e, "Exam not found.", 404)
    out = []
    for r in q("""SELECT r.*, u.roll, u.name, u.branch FROM exam_regs r JOIN users u ON u.id=r.user_id WHERE r.exam_id=? AND r.started IS NOT NULL
                  ORDER BY (r.finish_reason IN ('malpractice','violations')) DESC, r.violations DESC, u.roll""", (eid,)):
        ev = q("SELECT type, detail, ts, counted FROM violations WHERE exam_id=? AND user_id=? ORDER BY ts", (eid, r["user_id"]))
        sn = q1("SELECT COUNT(*) n, SUM(kind='id') idp, SUM(kind='event') evn FROM snapshots WHERE exam_id=? AND user_id=?", (eid, r["user_id"]))
        out.append({"user_id": r["user_id"], "roll": r["roll"], "name": r["name"], "branch": r["branch"], "violations": r["violations"], "finish_reason": r["finish_reason"],
                    "started": r["started"], "finished": r["finished"], "events": ev, "snapshots": sn["n"] or 0, "id_photo": bool(sn["idp"]), "event_snaps": sn["evn"] or 0})
    return {"exam": {"id": eid, "title": e["title"], "settings": exam_settings(e)}, "students": out}

# ---------------- practice hints
@route("GET", r"/api/problems/(\d+)/hint/(\d+)", "any")
def r_hint(h, m, u):
    p = q1("SELECT * FROM problems WHERE id=?", (int(m[1]),)); need(p and (p["practice"] or u["role"] == "admin"), "Problem not found.", 404)
    hints = (json.loads(p.get("meta") or "{}") or {}).get("hints") or []
    n = int(m[2]); need(0 <= n < len(hints), "No more hints.")
    ex("INSERT OR IGNORE INTO hint_uses(user_id,problem_id,n,ts) VALUES(?,?,?,?)", (u["id"], p["id"], n, time.time()))
    return {"hint": hints[n], "n": n, "total": len(hints)}

# ---------------- AI question generation
_ai_lock = threading.Lock()


def _ai_worker(job_id):
    with _ai_lock:
        job = q1("SELECT * FROM ai_jobs WHERE id=?", (job_id,)); p = json.loads(job["params"])
        ex("UPDATE ai_jobs SET status='running' WHERE id=?", (job_id,))
        cfg = ai_cfg(); titles = [r["title"] for r in q("SELECT title FROM problems")]
        log = lambda msg: ex("UPDATE ai_jobs SET log=log || ? WHERE id=?", (time.strftime("%H:%M:%S ") + msg + "\n", job_id))
        for i in range(job["total"]):
            if q1("SELECT status FROM ai_jobs WHERE id=?", (job_id,))["status"] == "cancelled": break
            prompt = ai.build_prompt(p, titles)
            spec, err = None, None
            for attempt in range(2):
                try:
                    log(f"Question {i + 1}: asking the AI model" + (" again" if attempt else ""))
                    text = ai.llm_call(cfg, ai.SYSTEM, prompt + (f"\n\nYour previous reply could not be used: {err}. Reply with valid JSON only." if err else ""))
                    spec = ai.extract_json(text)
                    log(f"Question {i + 1}: '{spec.get('title', '?')}' received, verifying with the judge")
                    prob, rep_, ok = ai.verify(spec, int(p.get("large_tests", 3)), float(p.get("time_limit", 2)))
                    prob["practice"] = 0 if p.get("exam_only", True) else 1
                    prob["meta"]["source"] = {"by": "ai", "model": cfg.get("ai_model"), "provider": cfg.get("ai_provider"), "request": {k: p.get(k) for k in ("tier", "company", "topic", "concept", "difficulty", "prompt")}}
                    ex("INSERT INTO ai_drafts(job_id,data,verified,report,status,created) VALUES(?,?,?,?, 'new', ?)", (job_id, json.dumps(prob), 1 if ok else 0, "\n".join(rep_), time.time()))
                    titles.append(prob["title"])
                    log(f"Question {i + 1}: {'VERIFIED' if ok else 'needs review'} - {rep_[0]}")
                    break
                except Exception as e:
                    err = str(e)[:300]; log(f"Question {i + 1}: problem - {err}")
                    if "HTTP 401" in err or "HTTP 403" in err or "Could not reach" in err: break
            ex("UPDATE ai_jobs SET done=done+1 WHERE id=?", (job_id,))
            if err and ("HTTP 401" in err or "HTTP 403" in err or "Could not reach" in err): log("Stopping: fix the AI settings and try again."); break
        st = q1("SELECT status FROM ai_jobs WHERE id=?", (job_id,))["status"]
        ex("UPDATE ai_jobs SET status=?, finished=? WHERE id=?", ("cancelled" if st == "cancelled" else "done", time.time(), job_id))


@route("POST", "/api/admin/ai/generate", "admin")
def r_aigen(h, m, u):
    cfg = ai_cfg()
    need(cfg.get("ai_provider"), "Set up the AI provider first in Settings → AI question generator.")
    b = h.body
    need(b.get("prompt") or b.get("concept") or b.get("topic"), "Describe what to generate: a request, a concept/title or a topic.")
    n = max(1, min(10, int(b.get("count", 3))))
    params = {k: b.get(k) for k in ("prompt", "concept", "topic", "difficulty", "tier", "company", "extra", "exam_only")}
    params.update({"hidden_tests": max(4, min(20, int(b.get("hidden_tests", 8)))), "large_tests": max(0, min(5, int(b.get("large_tests", 3)))),
                   "time_limit": max(1, min(5, float(b.get("time_limit", 2))))})
    jid = ex("INSERT INTO ai_jobs(params,status,total,created,created_by) VALUES(?, 'queued', ?, ?, ?)", (json.dumps(params), n, time.time(), u["id"]))
    threading.Thread(target=_ai_worker, args=(jid,), daemon=True).start()
    return {"job_id": jid}


@route("GET", "/api/admin/ai/jobs", "admin")
def r_aijobs(h, m, u):
    jobs = q("SELECT * FROM ai_jobs ORDER BY id DESC LIMIT 20")
    for j in jobs: j["params"] = json.loads(j["params"])
    drafts = q("SELECT id, job_id, data, verified, report, status, problem_id, created FROM ai_drafts WHERE status='new' OR created>=? ORDER BY id DESC LIMIT 200", (time.time() - 7 * 86400,))
    for d in drafts:
        x = json.loads(d.pop("data")); d.update({"title": x["title"], "topic": x["topic"], "difficulty": x["difficulty"], "tests": len(x["tests"]), "samples": sum(t["s"] for t in x["tests"])})
    return {"jobs": jobs, "drafts": drafts, "configured": bool(ai_cfg().get("ai_provider"))}


@route("POST", r"/api/admin/ai/jobs/(\d+)/cancel", "admin")
def r_aicancel(h, m, u):
    ex("UPDATE ai_jobs SET status='cancelled' WHERE id=? AND status IN ('queued','running')", (int(m[1]),)); return {"ok": True}


@route("GET", r"/api/admin/ai/drafts/(\d+)", "admin")
def r_aidraft(h, m, u):
    d = q1("SELECT * FROM ai_drafts WHERE id=?", (int(m[1]),)); need(d, "Not found", 404)
    d["data"] = json.loads(d["data"]); return d


@route("POST", r"/api/admin/ai/drafts/(\d+)/approve", "admin")
def r_aiapprove(h, m, u):
    d = q1("SELECT * FROM ai_drafts WHERE id=?", (int(m[1]),)); need(d and d["status"] == "new", "Draft not found or already handled.", 404)
    p = json.loads(d["data"])
    if "practice" in h.body: p["practice"] = 1 if h.body["practice"] else 0
    pid = save_problem(p, u["id"])
    ex("UPDATE ai_drafts SET status='approved', problem_id=? WHERE id=?", (pid, d["id"]))
    return {"problem_id": pid}


@route("POST", r"/api/admin/ai/drafts/(\d+)/discard", "admin")
def r_aidiscard(h, m, u):
    ex("UPDATE ai_drafts SET status='discarded' WHERE id=?", (int(m[1]),)); return {"ok": True}


@route("POST", r"/api/admin/ai/drafts/(\d+)/saved", "admin")
def r_aisaved(h, m, u):
    ex("UPDATE ai_drafts SET status='approved', problem_id=? WHERE id=?", (int(h.body.get("problem_id") or 0), int(m[1]))); return {"ok": True}


@route("POST", "/api/admin/ai/test", "admin")
def r_aitest(h, m, u):
    try:
        t = ai.llm_call(ai_cfg(), "Reply with the single word OK.", "Say OK.", max_tokens=1024, timeout=90)
        return {"ok": True, "reply": t.strip()[:100]}
    except Exception as e:
        return {"ok": False, "error": str(e)[:400]}

@route("GET", "/api/admin/packs", "admin")
def r_packs(h, m, u):
    return {"packs": pack_status()}


@route("POST", "/api/admin/packs/upload", "admin")
def r_pack_upload(h, m, u):
    items = h.body.get("problems"); name = re.sub(r"[^A-Za-z0-9_.-]", "_", str(h.body.get("filename") or "pack.json"))
    if not name.endswith(".json"): name += ".json"
    need(isinstance(items, list) and items, "This file is not a question pack (expected a JSON list of questions).")
    bad = []
    for i, p in enumerate(items):
        try: validate_problem(p)
        except ApiError as e: bad.append(f"#{i + 1} {p.get('title', '')}: {e.msg}")
    need(len(bad) < len(items), "No valid questions in this file. " + "; ".join(bad[:3]))
    os.makedirs(PACK_DIR, exist_ok=True)
    need(not os.path.exists(os.path.join(PACK_DIR, name)) or h.body.get("replace"), f"A pack named {name} is already installed.")
    tmp = os.path.join(PACK_DIR, name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f: json.dump(items, f)
    os.replace(tmp, os.path.join(PACK_DIR, name))
    n = load_packs()
    st = next((x for x in pack_status() if x["file"] == name), {})
    return {"added": n, "skipped": bad[:10], "status": st}


# ---------------- home access link (written by autostart\start_home_access_windows.bat, or typed in Settings)
def public_link():
    manual = (setting("home_link_manual", "") or "").strip()
    if manual: return manual
    fp = os.path.join(os.path.dirname(DB_PATH), "public_url.txt")
    try:
        if os.path.exists(fp) and time.time() - os.path.getmtime(fp) < 7 * 86400:
            v = open(fp, encoding="utf-8").read().strip()
            if v.startswith("https://"): return v
    except OSError: pass
    return ""


# ---------------- credit points, readiness and rankings
CREDIT_RULES = {"Easy": 10, "Medium": 20, "Hard": 30, "first_try_bonus": 0.2, "hint_penalty": 0.2, "hint_floor": 0.4,
                "exam_weight": 50, "malpractice_penalty": 25}


def readiness(t1, t2, t3, total):
    if t3 >= 10 and total >= 50: return "Product-ready (10+ LPA)"
    if t2 + t3 >= 10 and total >= 30: return "Specialist-ready (5–9 LPA)"
    if total >= 15: return "Service-ready (3–4.5 LPA)"
    return "Beginner"


def compute_rankings():
    """One pass over the database: credits, solved counts by level, timing and exam results for every active student."""
    R = CREDIT_RULES
    probs = {r["id"]: r for r in q("SELECT id, difficulty, tier FROM problems")}
    first_ac = {}; attempts = {}; subs = defaultdict(lambda: [0, 0])
    for r in q("SELECT user_id, problem_id, verdict, created FROM submissions WHERE exam_id IS NULL ORDER BY id"):
        k = (r["user_id"], r["problem_id"]); st = subs[r["user_id"]]; st[0] += 1
        if r["verdict"] == "AC": st[1] += 1
        if k in first_ac: continue
        if r["verdict"] == "AC": first_ac[k] = r["created"]
        else: attempts[k] = attempts.get(k, 0) + 1
    hints = {(r["user_id"], r["problem_id"]): r["n"] for r in q("SELECT user_id, problem_id, COUNT(*) n FROM hint_uses GROUP BY user_id, problem_id")}
    opens = {(r["user_id"], r["problem_id"]): r["first_ts"] for r in q("SELECT * FROM practice_opens")}
    exams = {e["id"]: e for e in q("SELECT * FROM exams")}
    ex_rows = defaultdict(list)
    for e in exams.values():
        if exam_status(e) != "ended": continue
        _, plist, _, rows, tm = exam_report(e["id"])
        for r in rows:
            if r["status"] != "Absent": ex_rows[r["user_id"]].append((r["score"], tm or 1, r.get("finish_reason") in ("malpractice", "violations")))
    act = defaultdict(set)
    for r in q("SELECT user_id, day FROM activity WHERE day>=?", (today(time.time() - 120 * 86400),)): act[r["user_id"]].add(r["day"])
    vio = {r["user_id"]: r["n"] for r in q("SELECT user_id, COUNT(*) n FROM violations GROUP BY user_id")}
    reg = {r["user_id"]: r for r in q("SELECT user_id, COUNT(*) reg, SUM(started IS NOT NULL) att FROM exam_regs GROUP BY user_id")}
    out = []
    by_user = defaultdict(list)
    for (uid, pid), t in first_ac.items():
        if pid in probs: by_user[uid].append((pid, t))
    td = datetime.date.today()
    for usr in q("SELECT * FROM users WHERE role='student' AND status='active'"):
        uid = usr["id"]; pc = 0.0; lv = {"Easy": 0, "Medium": 0, "Hard": 0}; tr = {"service-basic": 0, "service-advanced": 0, "premium": 0}
        times = []; first_try = 0; hint_solves = 0
        for pid, t in by_user.get(uid, []):
            p = probs[pid]; base = R.get(p["difficulty"], 10); lv[p["difficulty"]] = lv.get(p["difficulty"], 0) + 1; tr[p["tier"] or "service-basic"] = tr.get(p["tier"] or "service-basic", 0) + 1
            hn = hints.get((uid, pid), 0); f = max(R["hint_floor"], 1 - R["hint_penalty"] * hn)
            if hn: hint_solves += 1
            if attempts.get((uid, pid), 0) == 0: f += R["first_try_bonus"]; first_try += 1
            pc += base * f
            o = opens.get((uid, pid))
            if o and t >= o: times.append((t - o) / 60)
        ec = 0.0; pcts = []; mal = 0
        for sc, tm, m_ in ex_rows.get(uid, []):
            if m_: mal += 1; ec -= R["malpractice_penalty"]; pcts.append(0); continue
            pcts.append(100 * sc / tm); ec += R["exam_weight"] * sc / tm
        days = act.get(uid, set()); streak = 0; d = td
        if d.isoformat() not in days: d = d - datetime.timedelta(days=1)
        while d.isoformat() in days: streak += 1; d -= datetime.timedelta(days=1)
        times.sort(); solved = sum(lv.values()); st = subs.get(uid, [0, 0]); rg = reg.get(uid, {})
        out.append({**pub_user(usr), "credits": round(pc + ec, 1), "practice_credits": round(pc, 1), "exam_credits": round(ec, 1), "solved": solved,
                    "easy": lv["Easy"], "medium": lv["Medium"], "hard": lv["Hard"], "tier1": tr["service-basic"], "tier2": tr["service-advanced"], "tier3": tr["premium"],
                    "first_try": first_try, "hint_solves": hint_solves, "median_solve_min": round(times[len(times) // 2], 1) if times else None,
                    "submissions": st[0], "acceptance": round(100 * st[1] / st[0], 1) if st[0] else None, "streak": streak,
                    "active_days_30": sum(1 for x in days if x >= today(time.time() - 29 * 86400)), "last_active": max(days) if days else None,
                    "exams_registered": rg.get("reg", 0) or 0, "exams_attended": rg.get("att", 0) or 0, "exam_avg_pct": round(sum(pcts) / len(pcts), 1) if pcts else None,
                    "violations": vio.get(uid, 0), "malpractice": mal, "readiness": readiness(tr["service-basic"], tr["service-advanced"], tr["premium"], solved)})
    out.sort(key=lambda r: (-r["credits"], -r["solved"], r["median_solve_min"] if r["median_solve_min"] is not None else 1e9, r["roll"] or ""))
    for i, r in enumerate(out): r["rank"] = i + 1
    return out


_rank_cache = {"t": 0, "data": None}


def rankings_cached(max_age=30):
    if time.time() - _rank_cache["t"] > max_age or _rank_cache["data"] is None:
        _rank_cache["data"] = compute_rankings(); _rank_cache["t"] = time.time()
    return _rank_cache["data"]


@route("GET", "/api/leaderboard", "any")
def r_leaderboard(h, m, u):
    qs = parse_qs(urlparse(h.path).query); br = (qs.get("branch", [""])[0] or "").upper()
    rows = [r for r in rankings_cached() if not br or (r["branch"] or "").upper() == br]
    pub = lambda r, i: {"rank": i + 1, "overall_rank": r["rank"], "name": r["name"], "branch": r["branch"], "year": r["year"], "credits": r["credits"], "solved": r["solved"],
                        "easy": r["easy"], "medium": r["medium"], "hard": r["hard"], "streak": r["streak"], "readiness": r["readiness"], "me": r["id"] == u["id"]}
    lst = [pub(r, i) for i, r in enumerate(rows)]
    me = next((x for x in lst if x["me"]), None)
    return {"top": lst[:100], "me": me, "total": len(lst), "rules": CREDIT_RULES, "branches": sorted({r["branch"] for r in rankings_cached() if r["branch"]})}


@route("GET", "/api/admin/rankings", "admin")
def r_rankings(h, m, u):
    return {"rows": rankings_cached(5), "rules": CREDIT_RULES}


# ---------------- CSV exports
def csv_text(header, rows):
    b = io.StringIO(); w = csv.writer(b); w.writerow(header); w.writerows(rows); return "\ufeff" + b.getvalue()


def fmt_ts(t): return datetime.datetime.fromtimestamp(t).strftime("%d-%m-%Y %H:%M") if t else ""


@route("GET", r"/api/admin/export/([a-z\-]+)\.csv", "admin")
def r_export(h, m, u):
    kind = m[1]; qs = parse_qs(urlparse(h.path).query); eid = int(qs.get("exam", ["0"])[0] or 0)
    if kind == "rankings":
        rows = rankings_cached(5); br = (qs.get("branch", [""])[0] or "").upper()
        rows = [r for r in rows if not br or (r["branch"] or "").upper() == br]
        hd = ["Rank", "Roll", "Name", "Branch", "Section", "Year", "Email", "Phone", "Credits", "Practice credits", "Exam credits", "Readiness", "Solved", "Easy", "Medium", "Hard",
              "Service-level solved", "Specialist-level solved", "Product-level solved", "Solved on first try", "Solved with hints", "Median solve time (min)", "Practice submissions",
              "Acceptance %", "Current streak (days)", "Active days (30)", "Last active", "Exams registered", "Exams attended", "Average exam %", "Violations", "Malpractice terminations"]
        return ("student-rankings.csv", csv_text(hd, [[r["rank"], r["roll"], r["name"], r["branch"], r["section"], r["year"], r["email"], r["phone"], r["credits"], r["practice_credits"], r["exam_credits"],
                 r["readiness"], r["solved"], r["easy"], r["medium"], r["hard"], r["tier1"], r["tier2"], r["tier3"], r["first_try"], r["hint_solves"], r["median_solve_min"], r["submissions"],
                 r["acceptance"], r["streak"], r["active_days_30"], r["last_active"], r["exams_registered"], r["exams_attended"], r["exam_avg_pct"], r["violations"], r["malpractice"]] for r in rows]))
    if kind == "students":
        rows = student_rows()
        return ("students.csv", csv_text(["Roll", "Name", "Branch", "Section", "Year", "Email", "Phone", "Status", "Practice solved", "Practice attempted", "Practice submissions", "Active days (30)", "Exams registered", "Exams attended", "Registered on"],
                                         [[r["roll"], r["name"], r["branch"], r["section"], r["year"], r["email"], r["phone"], r["status"], r["practice_solved"], r["practice_attempted"], r["practice_subs"], r["active_days_30"], r["exams_registered"], r["exams_attended"], fmt_ts(r["created"])] for r in rows]))
    if kind in ("results", "shortlist"):
        e, plist, titles, rows, tm = exam_report(eid)
        min_pct = float(qs.get("min_pct", ["0"])[0] or 0); max_v = int(qs.get("max_v", ["99"])[0] or 99)
        if kind == "shortlist": rows = [r for r in rows if r["status"] != "Absent" and r["percent"] >= min_pct and r["violations"] <= max_v and r["finish_reason"] not in ("violations", "malpractice")]
        hdr = ["Rank", "Roll", "Name", "Branch", "Section", "Status", "Score", f"Out of {tm:g}", "Percent"] + [f"{titles.get(int(x['id']), '?')} ({x['marks']:g})" for x in plist] + ["Violations", "Ended by", "Started", "Finished", "Time to last gain (min)", "Submissions"]
        return (f"{kind}-exam-{eid}.csv", csv_text(hdr, [[r.get("rank", ""), r["roll"], r["name"], r["branch"], r["section"], r["status"], r["score"], tm, r["percent"]] + [p["score"] for p in r["per"]] +
                                                        [r["violations"], r["finish_reason"] or "", fmt_ts(r["started"]), fmt_ts(r["finished"]), r["time_used_min"] or "", r["submissions"]] for r in rows]))
    if kind == "violations":
        rows = r_avio(h, [None, str(eid)], u)["violations"]
        return (f"violations-exam-{eid}.csv", csv_text(["Time", "Roll", "Name", "Branch", "Type", "Detail", "Counted"], [[fmt_ts(r["ts"]), r["roll"], r["name"], r["branch"], r["type"], r["detail"], "yes" if r["counted"] else "no"] for r in rows]))
    if kind == "attendance":
        d = r_aatt(h, m, u)
        return ("attendance.csv", csv_text(["Roll", "Name", "Branch"] + [f"{e['title']} ({fmt_ts(e['start_ts'])[:10]})" for e in d["exams"]] + ["Present", "Held", "Attendance %", "Practice days (30)"],
                                           [[r["roll"], r["name"], r["branch"]] + r["marks"] + [r["present"], r["held"], r["pct"] if r["pct"] is not None else "", r["practice_days_30"]] for r in d["rows"]]))
    if kind == "problems":
        rows = r_aprobs(h, m, u)["problems"]
        return ("question-bank.csv", csv_text(["ID", "Title", "Topic", "Level", "Points", "Tests", "Samples", "In practice", "Students tried", "Students solved", "Submissions"],
                                              [[r["id"], r["title"], r["topic"], r["difficulty"], r["points"], r["tests"], r["samples"], "yes" if r["practice"] else "no", r["users"], r["solved"], r["subs"]] for r in rows]))
    if kind == "bank-json":
        # written row by row to a file and streamed, so even a very large bank never has to fit in memory
        fp = os.path.join(os.path.dirname(DB_PATH), "question-bank-export.json")
        with open(fp, "w", encoding="utf-8") as f:
            f.write("[")
            ids = [r["id"] for r in q("SELECT id FROM problems ORDER BY id")]
            for n, pid in enumerate(ids):
                p = q1("SELECT * FROM problems WHERE id=?", (pid,))
                head = {k: p[k] for k in ("title", "topic", "difficulty", "statement", "input_format", "output_format", "constraints", "time_limit", "points", "practice")}
                head["meta"] = json.loads(p.get("meta") or "{}") or {}
                f.write(("," if n else "") + "\n" + json.dumps(head)[:-1] + ', "tests": ' + (p["tests"] or "[]") + "}")
            f.write("\n]\n")
        return ("question-bank.json", {"file": fp})
    raise ApiError(404, "Unknown export")

# ------------------------------------------------------------------ HTTP
TRUST_PROXY = os.environ.get("VCP_TRUST_PROXY", "") == "1"


class Handler(BaseHTTPRequestHandler):
    server_version = "VIEWCodePrep/1.0"

    @property
    def ip(self):
        if TRUST_PROXY or self.client_address[0] in ("127.0.0.1", "::1"):
            v = self.headers.get("CF-Connecting-IP") or (self.headers.get("X-Forwarded-For") or "").split(",")[0].strip()
            if v: return v
        return self.client_address[0]
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        # BaseHTTPRequestHandler may pass HTTPStatus objects in args when
        # logging errors. Format first so the message is always a string.
        message = fmt % args if args else fmt
        if "/api/" in message and "heartbeat" not in message:
            print(f"{self.address_string()} {message}")

    def _send_file(self, fp, name):
        size = os.path.getsize(fp)
        self.send_response(200)
        self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(size))
        self.send_header("Content-Disposition", f'attachment; filename="{name}"'); self.send_header("Cache-Control", "no-store")
        self.end_headers()
        with open(fp, "rb") as f:
            while True:
                b = f.read(1 << 20)
                if not b: break
                self.wfile.write(b)

    def _send(self, code, body, ctype="application/json; charset=utf-8", extra=None):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        if getattr(self, "set_cookie", None): self.send_header("Set-Cookie", self.set_cookie)
        for k, v in (extra or {}).items(): self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def _user(self):
        self.token = None
        for part in (self.headers.get("Cookie") or "").split(";"):
            k, _, v = part.strip().partition("=")
            if k == "vcp": self.token = v
        if not self.token: return None
        s = q1("SELECT * FROM sessions WHERE token=?", (self.token,))
        if not s or time.time() - s["last_seen"] > 86400: return None
        if time.time() - s["last_seen"] > 60: ex("UPDATE sessions SET last_seen=? WHERE token=?", (time.time(), self.token))
        u = q1("SELECT * FROM users WHERE id=?", (s["user_id"],))
        return u if u and u["status"] == "active" else None

    def _static(self, path):
        if path in ("/", "/index.html"): path = "/index.html"
        fp = os.path.normpath(os.path.join(STATIC, path.lstrip("/")))
        if not fp.startswith(STATIC) or not os.path.isfile(fp):
            fp = os.path.join(STATIC, "index.html")
        with open(fp, "rb") as f: data = f.read()
        ctype = mimetypes.guess_type(fp)[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype.endswith("javascript"): ctype += "; charset=utf-8"
        self._send(200, data, ctype)

    def _handle(self, method):
        self.set_cookie = None
        path = urlparse(self.path).path
        if not path.startswith("/api/"):
            if method != "GET": return self._send(405, '{"error":"Method not allowed"}')
            return self._static(path)
        try:
            self.body = {}
            if method in ("POST", "PUT"):
                n = int(self.headers.get("Content-Length") or 0)
                need(n <= (120_000_000 if path == "/api/admin/packs/upload" else 3_000_000), "Request too large.", 413)
                raw = self.rfile.read(n) if n else b""
                self.body = json.loads(raw or b"{}")
                need(isinstance(self.body, dict), "Bad request.")
                # basic CSRF guard: JSON requests must come from this site
                origin = self.headers.get("Origin")
                if origin and urlparse(origin).netloc != self.headers.get("Host"): raise ApiError(403, "Cross-site request blocked.")
            for meth, rx, role, fn in ROUTES:
                if meth != method: continue
                mm = rx.match(path)
                if not mm: continue
                u = self._user() if role else None
                if role:
                    need(u, "Please log in.", 401)
                    if role == "admin": need(u["role"] == "admin", "Trainer access only.", 403)
                    if role == "student": need(u["role"] == "student", "Student access only.", 403)
                    if u["role"] == "student": touch_activity(u["id"])
                res = fn(self, mm, u)
                if isinstance(res, tuple) and len(res) == 3:
                    return self._send(200, res[1], res[2], {"Cache-Control": "private, max-age=3600"})
                if isinstance(res, tuple) and isinstance(res[1], dict) and res[1].get("file"):
                    return self._send_file(res[1]["file"], res[0])
                if isinstance(res, tuple):
                    fn_, text = res
                    return self._send(200, text, "text/csv; charset=utf-8" if fn_.endswith(".csv") else "application/json", {"Content-Disposition": f'attachment; filename="{fn_}"'})
                return self._send(200, json.dumps(res))
            raise ApiError(404, "Not found")
        except ApiError as e:
            self._send(e.code, json.dumps({"error": e.msg}))
        except json.JSONDecodeError:
            self._send(400, json.dumps({"error": "Bad JSON"}))
        except Exception as e:
            import traceback; traceback.print_exc()
            self._send(500, json.dumps({"error": "Server error: " + str(e)[:200]}))

    def do_GET(self): self._handle("GET")
    def do_POST(self): self._handle("POST")
    def do_PUT(self): self._handle("PUT")
    def do_DELETE(self): self._handle("DELETE")


def main():
    ap = argparse.ArgumentParser(description="VIEW CodePrep server")
    ap.add_argument("--host", default="0.0.0.0"); ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--cert", help="TLS certificate file (enables HTTPS)"); ap.add_argument("--key", help="TLS private key file")
    ap.add_argument("--reset-admin", metavar="NEW_PASSWORD", help="set a new password for the 'admin' trainer account and exit")
    a = ap.parse_args()
    if a.reset_admin:
        init_data(); s_, h_ = hash_pw(a.reset_admin)
        ex("UPDATE users SET salt=?, pw=?, status='active' WHERE roll='admin'", (s_, h_)); ex("DELETE FROM sessions WHERE user_id=(SELECT id FROM users WHERE roll='admin')")
        print("Trainer password updated."); return
    print("VIGNAN'S INSTITUTE OF ENGINEERING FOR WOMEN - CodePrep")
    init_data()
    tv = judge.tool_versions()
    for k, v in tv.items(): print(f"  {judge.LANGS[k]['name']:<14} {v or 'NOT FOUND - install it to enable this language'}")
    if not all(tv.values()):
        print("\n  Some compilers are missing. Windows: run install_compilers_windows.bat as administrator, then restart.")
        print("  Ubuntu: sudo apt install -y gcc g++ default-jdk    (details: SETUP_GUIDE.md, section 3)")
    threading.Thread(target=_pack_scheduler, daemon=True).start()
    srv = ThreadingHTTPServer((a.host, a.port), Handler)
    srv.daemon_threads = True
    scheme = "http"
    if a.cert and a.key:
        import ssl
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); ctx.load_cert_chain(a.cert, a.key)
        srv.socket = ctx.wrap_socket(srv.socket, server_side=True); scheme = "https"
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(("10.255.255.255", 1)); ip = s.getsockname()[0]; s.close()
    except Exception: ip = "127.0.0.1"
    print(f"\n  Open on this computer : {scheme}://localhost:{a.port}\n  Students on the LAN   : {scheme}://{ip}:{a.port}\n  Press Ctrl+C to stop.\n")
    if scheme == "http": print("  Note: webcam proctoring for home exams needs HTTPS (see SETUP_GUIDE.md, section 9).\n")
    try: srv.serve_forever()
    except KeyboardInterrupt: print("Stopped.")


if __name__ == "__main__":
    main()
