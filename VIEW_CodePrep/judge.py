"""Code judge for C, C++, Java and Python.

Each submission is compiled once in a fresh temporary folder and then run
against every test case with time, memory and output limits.
"""
import os, re, sys, shutil, subprocess, tempfile, time, threading, signal

IS_WIN = os.name == "nt"
MAX_OUT = 4 * 1024 * 1024          # bytes of program output kept per test
SLOTS = threading.BoundedSemaphore(max(1, int(os.environ.get("VCP_JUDGE_SLOTS", 0)) or (os.cpu_count() or 2)))
# On Linux, when the server runs as root (e.g. in Docker), student programs run as an
# unprivileged user so they cannot read the database or the server files.
JUDGE_UID = int(os.environ.get("VCP_JUDGE_UID", "65534" if (not IS_WIN and hasattr(os, "geteuid") and os.geteuid() == 0) else "-1"))

LANGS = {
    "c":      {"name": "C (GCC)",      "ext": ".c"},
    "cpp":    {"name": "C++17 (G++)",  "ext": ".cpp"},
    "java":   {"name": "Java",         "ext": ".java"},
    "python": {"name": "Python 3",     "ext": ".py"},
}

STARTERS = {
    "c": '#include <stdio.h>\n\nint main() {\n    // Read input with scanf and print the answer with printf\n    \n    return 0;\n}\n',
    "cpp": '#include <bits/stdc++.h>\nusing namespace std;\n\nint main() {\n    ios::sync_with_stdio(false);\n    cin.tie(nullptr);\n    // Read input with cin and print the answer with cout\n    \n    return 0;\n}\n',
    "java": 'import java.util.*;\nimport java.io.*;\n\npublic class Main {\n    public static void main(String[] args) throws IOException {\n        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));\n        // Read input and print the answer with System.out.println\n        \n    }\n}\n',
    "python": 'import sys\n\ndef main():\n    data = sys.stdin.read().split("\\n")\n    # Parse the input from data and print the answer\n    \n\nmain()\n',
}


# ------------------------------------------------------------------ finding compilers
import glob
_WIN_DIRS = [
    r"C:\mingw64\bin", r"C:\mingw32\bin", r"C:\MinGW\bin", r"C:\msys64\ucrt64\bin", r"C:\msys64\mingw64\bin", r"C:\msys64\clang64\bin",
    r"C:\TDM-GCC-64\bin", r"C:\TDM-GCC-32\bin", r"C:\Program Files\CodeBlocks\MinGW\bin", r"C:\Program Files (x86)\CodeBlocks\MinGW\bin",
    r"C:\Program Files (x86)\Dev-Cpp\MinGW64\bin", r"C:\Program Files (x86)\Embarcadero\Dev-Cpp\TDM-GCC-64\bin", r"C:\Program Files\mingw64\bin",
    r"C:\Program Files\mingw-w64\*\mingw64\bin", r"C:\ProgramData\chocolatey\lib\mingw\tools\install\mingw64\bin",
    os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\*\mingw64\bin"),
    os.path.expandvars(r"%JAVA_HOME%\bin"), r"C:\Program Files\Java\jdk*\bin", r"C:\Program Files\Eclipse Adoptium\jdk*\bin",
    r"C:\Program Files\Microsoft\jdk*\bin", r"C:\Program Files\Zulu\zulu*\bin", r"C:\Program Files\Amazon Corretto\jdk*\bin",
    r"C:\Program Files\BellSoft\LibericaJDK*\bin",
]
_TOOL_DIRS = []      # folders added to PATH for compilers found outside PATH
_found = {}


def find_tool(name):
    """Return the full path of a compiler (gcc, g++, javac, java), searching PATH and common install folders."""
    if name in _found: return _found[name]
    env_key = {"gcc": "VCP_GCC", "g++": "VCP_GXX", "javac": "VCP_JAVAC", "java": "VCP_JAVA"}.get(name)
    p = os.environ.get(env_key or "") or shutil.which(name)
    if not p and IS_WIN:
        for pat in _WIN_DIRS:
            for d in sorted(glob.glob(pat), reverse=True):
                c = os.path.join(d, name + ".exe")
                if os.path.isfile(c): p = c; break
            if p: break
    if not p and not IS_WIN:
        for pat in ["/usr/lib/jvm/*/bin", "/usr/local/bin", "/opt/homebrew/bin", "/opt/homebrew/opt/openjdk/bin"]:
            for d in sorted(glob.glob(pat), reverse=True):
                if os.path.isfile(os.path.join(d, name)): p = os.path.join(d, name); break
            if p: break
    if p:
        d = os.path.dirname(os.path.abspath(p))
        if d not in _TOOL_DIRS: _TOOL_DIRS.append(d)
    _found[name] = p
    return p


MISSING_HELP = {
    "gcc": "The C compiler (gcc) is not installed on the server computer. Trainer: install GCC (see SETUP_GUIDE.md, section 3) and restart the server.",
    "g++": "The C++ compiler (g++) is not installed on the server computer. Trainer: install G++ (see SETUP_GUIDE.md, section 3) and restart the server.",
    "javac": "Java (JDK) is not installed on the server computer. Trainer: install a JDK such as Eclipse Temurin and restart the server.",
    "java": "Java (JDK) is not installed on the server computer. Trainer: install a JDK such as Eclipse Temurin and restart the server.",
}


def tool_versions():
    out = {}
    for k, cmd in {"c": [find_tool("gcc") or "gcc", "--version"], "cpp": [find_tool("g++") or "g++", "--version"], "java": [find_tool("javac") or "javac", "-version"], "python": [sys.executable, "--version"]}.items():
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
            line = (r.stdout or r.stderr).strip().splitlines()
            out[k] = next((l for l in line if not l.startswith("Picked up")), "available")
        except Exception:
            out[k] = None
    return out


def norm(s):
    s = (s or "").replace("\r", "")
    lines = [l.rstrip() for l in s.split("\n")]
    while lines and lines[-1] == "": lines.pop()
    while lines and lines[0] == "": lines.pop(0)
    return "\n".join(lines)


def _env():
    keep = {k: os.environ[k] for k in ("PATH", "SYSTEMROOT", "TEMP", "TMP", "JAVA_HOME", "LANG") if k in os.environ}
    if _TOOL_DIRS:
        keep["PATH"] = os.pathsep.join(_TOOL_DIRS + [keep.get("PATH", "")])
    keep["PYTHONIOENCODING"] = "utf-8"
    keep["PYTHONDONTWRITEBYTECODE"] = "1"
    return keep


def _limits(cpu_s, mem_mb, java=False):
    if IS_WIN:
        return None
    import resource
    def f():
        os.setsid()
        resource.setrlimit(resource.RLIMIT_CPU, (cpu_s, cpu_s + 1))
        resource.setrlimit(resource.RLIMIT_FSIZE, (16 * 1024 * 1024, 16 * 1024 * 1024))
        if not java:
            m = mem_mb * 1024 * 1024
            resource.setrlimit(resource.RLIMIT_AS, (m, m))
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        if JUDGE_UID >= 0:
            resource.setrlimit(resource.RLIMIT_NPROC, (512, 512))
            os.setgroups([]); os.setgid(JUDGE_UID); os.setuid(JUDGE_UID)
    return f


def _run(cmd, cwd, stdin_text, timeout, mem_mb=512, java=False):
    """Run one process; return (stdout, stderr, exit_code, elapsed_ms, timed_out)."""
    out_f = tempfile.TemporaryFile(dir=cwd)
    err_f = tempfile.TemporaryFile(dir=cwd)
    t0 = time.perf_counter()
    kw = dict(cwd=cwd, stdin=subprocess.PIPE, stdout=out_f, stderr=err_f, env=_env())
    if IS_WIN:
        kw["creationflags"] = 0x08000000 | 0x00000200   # no window, new process group
    else:
        kw["preexec_fn"] = _limits(int(timeout) + 1, mem_mb, java)
    timed_out = False
    try:
        p = subprocess.Popen(cmd, **kw)
    except (FileNotFoundError, PermissionError, OSError) as ex:
        name = os.path.splitext(os.path.basename(str(cmd[0])))[0]
        return "", MISSING_HELP.get(name, f"Could not start {cmd[0]}: {ex}"), -1, 0, False
    try:
        p.communicate(input=(stdin_text or "").encode("utf-8"), timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        try:
            if IS_WIN: p.kill()
            else: os.killpg(p.pid, signal.SIGKILL)
        except Exception:
            p.kill()
        p.wait()
    except Exception:
        p.kill(); p.wait()
    ms = int((time.perf_counter() - t0) * 1000)
    out_f.seek(0); err_f.seek(0)
    out = out_f.read(MAX_OUT + 1).decode("utf-8", "replace")
    err = err_f.read(20000).decode("utf-8", "replace")
    out_f.close(); err_f.close()
    if len(out) > MAX_OUT:
        out = out[:MAX_OUT]; err = (err + "\nOutput limit exceeded").strip()
    err = "\n".join(l for l in err.splitlines() if not l.startswith("Picked up "))
    return out, err, p.returncode, ms, timed_out


def _java_class(code):
    m = re.search(r"public\s+(?:final\s+|abstract\s+)*class\s+([A-Za-z_]\w*)", code)
    return m.group(1) if m else "Main"


def compile_code(lang, code, work):
    """Compile. Returns (run_cmd, error_text or None)."""
    exe = os.path.join(work, "main.exe") if IS_WIN else "./main"
    if lang == "c":
        with open(os.path.join(work, "main.c"), "w", encoding="utf-8") as f: f.write(code)
        if not find_tool("gcc"): return None, MISSING_HELP["gcc"]
        o, e, rc, _, to = _run([find_tool("gcc"), "-O2", "-std=gnu11", "-o", "main", "main.c", "-lm"] + (["-static"] if IS_WIN else []), work, "", 30, 1024)
        return ([exe] if rc == 0 and not to else None), (None if rc == 0 and not to else (e or o or "Compilation failed")[:6000])
    if lang == "cpp":
        with open(os.path.join(work, "main.cpp"), "w", encoding="utf-8") as f: f.write(code)
        if not find_tool("g++"): return None, MISSING_HELP["g++"]
        o, e, rc, _, to = _run([find_tool("g++"), "-O2", "-std=gnu++17", "-o", "main", "main.cpp"] + (["-static"] if IS_WIN else []), work, "", 45, 2048)
        return ([exe] if rc == 0 and not to else None), (None if rc == 0 and not to else (e or o or "Compilation failed")[:6000])
    if lang == "java":
        cls = _java_class(code)
        with open(os.path.join(work, cls + ".java"), "w", encoding="utf-8") as f: f.write(code)
        if not find_tool("javac") or not find_tool("java"): return None, MISSING_HELP["javac"]
        o, e, rc, _, to = _run([find_tool("javac"), "-encoding", "UTF-8", "-nowarn", cls + ".java"], work, "", 60, 2048, java=True)
        if rc != 0 or to:
            return None, (e or o or "Compilation failed")[:6000]
        return [find_tool("java"), "-Xss64m", "-Xmx256m", "-XX:+UseSerialGC", "-XX:TieredStopAtLevel=1", "-cp", ".", cls], None
    if lang == "python":
        with open(os.path.join(work, "main.py"), "w", encoding="utf-8") as f: f.write(code)
        try:
            compile(code, "main.py", "exec")
        except SyntaxError as ex:
            return None, f'File "main.py", line {ex.lineno}\n  {(ex.text or "").rstrip()}\nSyntaxError: {ex.msg}'
        return [sys.executable, "main.py"], None
    return None, "Unsupported language"


def time_limit_for(lang, base):
    base = float(base or 2)
    return {"c": base, "cpp": base, "java": base * 2 + 1, "python": base * 3}.get(lang, base)


def judge(lang, code, tests, base_tl=2, stop_on_tle=2, out_limit=20000):
    """tests: list of {"i": input, "o": expected or None}. Returns dict with per-test results."""
    if lang not in LANGS:
        return {"verdict": "CE", "compile_error": "Unsupported language", "results": [], "passed": 0, "total": len(tests)}
    if not code or not code.strip():
        return {"verdict": "CE", "compile_error": "Empty program", "results": [], "passed": 0, "total": len(tests)}
    if len(code) > 100_000:
        return {"verdict": "CE", "compile_error": "Program is too long (limit 100 KB)", "results": [], "passed": 0, "total": len(tests)}
    tl = time_limit_for(lang, base_tl)
    with SLOTS:
        work = tempfile.mkdtemp(prefix="vcp_")
        if JUDGE_UID >= 0: os.chmod(work, 0o777)
        try:
            cmd, cerr = compile_code(lang, code, work)
            if cerr is not None:
                return {"verdict": "CE", "compile_error": cerr, "results": [], "passed": 0, "total": len(tests)}
            res, passed, tles = [], 0, 0
            for t in tests:
                if tles >= stop_on_tle:
                    res.append({"v": "TLE", "ms": None, "out": "", "err": "Skipped after repeated time limit exceeded"}); continue
                out, err, rc, ms, to = _run(cmd, work, t.get("i", ""), tl, 512, java=(lang == "java"))
                if to: v = "TLE"; tles += 1
                elif "Output limit exceeded" in err: v = "OLE"
                elif rc != 0:
                    v = "RE"
                    if not err:
                        err = f"Program exited with code {rc}" + (" (possibly memory limit or segmentation fault)" if rc in (-11, -9, 139, 137) or rc < 0 else "")
                elif t.get("o") is None: v = "OK"
                else: v = "AC" if norm(out) == norm(t["o"]) else "WA"
                if v == "AC": passed += 1
                res.append({"v": v, "ms": ms, "out": out[:out_limit], "err": err[:4000]})
            total = len(tests)
            order = ["CE", "RE", "TLE", "OLE", "WA"]
            if total and passed == total: verdict = "AC"
            else: verdict = next((x for x in order if any(r["v"] == x for r in res)), "OK" if all(r["v"] == "OK" for r in res) else "WA")
            return {"verdict": verdict, "results": res, "passed": passed, "total": total, "compile_error": None,
                    "max_ms": max([r["ms"] or 0 for r in res] or [0])}
        finally:
            shutil.rmtree(work, ignore_errors=True)
