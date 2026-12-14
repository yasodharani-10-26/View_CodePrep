"""AI question generation for CodePrep.

The language model writes the problem, edge-case inputs, a random-input generator
and two reference solutions (Python and C++). Expected outputs are NEVER taken
from the model: CodePrep runs the reference solutions in its own judge and
cross-checks that both agree on every test before a question is marked verified.
"""
import json, re, time, urllib.request, urllib.error
import judge

TIERS = {
    "service-basic": ("Service companies, standard roles (about 3-4.5 LPA band)",
        "Easy to Medium. Arrays, strings, math, sorting, basic hashing, simple greedy, simple recursion, matrices, pattern-style "
        "logic. N up to 10^5 with O(N log N), or N up to 2000 where O(N^2) is fine. Story-style statements like typical online "
        "assessment rounds of large service companies."),
    "service-advanced": ("Service companies, specialist/digital roles (about 5-9 LPA band)",
        "Medium to Hard. Prefix sums, two pointers, sliding window, binary search on the answer, greedy that needs proof, "
        "dynamic programming (1D/2D, knapsack, LIS, partitions), graphs (BFS/DFS, shortest paths, connected components), bit "
        "manipulation, combinatorics with modulo 10^9+7. N up to 10^5 or 10^6, so an O(N log N) or O(N) solution is required "
        "and a brute force must fail the large hidden tests."),
    "premium": ("Premium roles and product companies (10+ LPA band)",
        "Hard. Advanced DP (bitmask, interval, digit, DP on trees), segment tree or Fenwick tree, DSU, Dijkstra/0-1 BFS, "
        "topological ordering, number theory (modular inverse, sieve, gcd tricks), string algorithms (KMP, Z, rolling hash), "
        "monotonic stack/deque. Tight constraints; naive approaches must time out on hidden tests."),
}

SYSTEM = """You are an expert competitive-programming problem setter who prepares coding questions for campus placement \
online assessments in India (companies such as Infosys, TCS, Wipro, Accenture, Cognizant, Capgemini and product companies). \
You write original, unambiguous problems with exact input/output formats, and correct, efficient reference solutions. \
You always answer with ONE JSON object and nothing else."""

SCHEMA = """Return exactly one JSON object with these keys:
{
 "title": "short title",
 "topic": "one topic name",
 "difficulty": "Easy" | "Medium" | "Hard",
 "statement": "full problem statement in plain text (story style allowed). Include a short explanation of sample 1 at the end.",
 "input_format": "exact description of stdin",
 "output_format": "exact description of stdout",
 "constraints": "all constraints, e.g. 1 <= N <= 10^5",
 "sample_inputs": ["2 complete sample stdin strings"],
 "test_inputs": ["EDGE_COUNT complete stdin strings covering edge cases"],
 "generator_python": "a complete Python 3 program that reads one integer seed from stdin and prints ONE valid random test input that respects every constraint (use random.seed(seed)); for large tests use sizes near the maximum constraints",
 "solution_python": "complete correct Python 3 program reading stdin and printing the answer",
 "solution_cpp": "complete correct C++17 program reading stdin and printing the answer, using an optimal algorithm",
 "hints": ["hint 1 (gentle nudge)", "hint 2 (key idea)", "hint 3 (algorithm outline, still no code)"],
 "approach": "3-6 sentences on the intended algorithm and its time complexity"
}"""

RULES = """Rules:
- The output for every valid input must be UNIQUE (no "print any valid answer"); define tie-breaking if needed.
- Prefer integers. If decimals are unavoidable, state exact rounding (e.g. print with exactly 2 digits after the decimal point).
- No interactive problems, no special judges, no huge outputs (keep output under 10^5 numbers).
- Constraints must match the intended complexity for a 1-2 second C++ time limit (about 10^8 simple operations).
- Edge-case test_inputs must include: smallest possible input, all-equal values, sorted and reverse-sorted data where relevant, \
negative numbers or zeros when allowed, and tricky boundary values. Every test input must satisfy the constraints exactly.
- Python and C++ solutions must produce identical output for every input. Read all input robustly (tokens may be split across lines).
- Do not copy a well-known problem statement verbatim; write an original story and wording.
- Hints must never contain code."""


def build_prompt(p, avoid_titles):
    tier = TIERS.get(p.get("tier") or "", None)
    edge = max(2, int(p.get("hidden_tests", 8)) - int(p.get("large_tests", 3)))
    lines = []
    if p.get("prompt"):
        lines.append("TRAINER REQUEST: " + p["prompt"].strip())
    if p.get("concept"): lines.append("Concept / title to base the problem on: " + p["concept"].strip())
    if p.get("topic"): lines.append("Topic: " + p["topic"])
    if p.get("difficulty") and p["difficulty"] != "Any": lines.append("Required difficulty: " + p["difficulty"])
    if tier: lines.append(f"Target hiring level: {tier[0]}. Expected style and depth: {tier[1]}")
    if p.get("company"): lines.append("Company / role to model: " + p["company"].strip() + ". Follow that company's known online coding round style if you know it; otherwise follow the hiring level above.")
    if p.get("extra"): lines.append("Additional requirements: " + p["extra"].strip())
    if avoid_titles: lines.append("Do NOT repeat any of these existing problems (make a clearly different task): " + "; ".join(avoid_titles[-60:]))
    lines += ["", SCHEMA.replace("EDGE_COUNT", str(edge)), "", RULES]
    return "\n".join(lines)


def _friendly(code, msg, prov, base, model):
    """Turns a provider error into a plain-English hint for the trainer."""
    m = msg.lower(); tip = ""
    if code in (401, 403) or "api key not valid" in m or "invalid api key" in m or "permission" in m:
        tip = "The API key was rejected. Copy the key again (no spaces) and click Save before testing."
    elif code == 404 or "not found" in m or "does not exist" in m:
        tip = (f"The model name '{model}' was not found. Copy the exact model name from the provider's list"
               + (" (Google AI Studio → model picker, e.g. a 'gemini-…-flash' name, without 'models/')." if "generativelanguage" in base else "."))
    elif code == 429 or "quota" in m or "rate limit" in m or "resource_exhausted" in m:
        tip = "Free-tier limit reached. Wait a minute (or until tomorrow for a daily limit) and try again, or generate fewer questions at a time."
    elif code == 400 and ("location" in m or "region" in m):
        tip = "This provider is not available from your network's region."
    elif code == 400:
        tip = "The provider refused the request. Check the base URL and model name."
    return f"AI service returned HTTP {code}. {tip}\nDetails: {msg[:300]}"


def llm_call(cfg, system, user, max_tokens=8000, timeout=240):
    prov = cfg.get("ai_provider") or "anthropic"
    key = (cfg.get("ai_api_key") or "").strip()
    model = (cfg.get("ai_model") or ("claude-sonnet-5-5" if prov == "anthropic" else "")).strip()
    base = (cfg.get("ai_base_url") or "").strip()
    if prov != "anthropic":
        need_model = "Enter a model name in Settings (for Gemini, copy a 'gemini-…-flash' name from Google AI Studio)."
        if not model: raise RuntimeError(need_model)
        if model.startswith("models/"): model = model[7:]
    if prov == "anthropic":
        url = (base or "https://api.anthropic.com").rstrip("/") + "/v1/messages"
        body = {"model": model, "max_tokens": max_tokens, "system": system, "messages": [{"role": "user", "content": user}]}
        headers = {"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"}
    else:
        base = (base or "https://api.openai.com/v1").rstrip("/")
        if base.endswith("/chat/completions"): base = base[: -len("/chat/completions")]
        url = base + "/chat/completions"
        body = {"model": model, "max_tokens": max_tokens, "temperature": 0.7, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
        if "generativelanguage.googleapis.com" in base:
            body["reasoning_effort"] = "low"     # Gemini "thinking" otherwise uses up the token budget
            if max_tokens >= 4000: body["max_tokens"] = max(max_tokens, 16000)
        headers = {"content-type": "application/json"}
        if key: headers["authorization"] = "Bearer " + key
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            d = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        msg = e.read().decode("utf-8", "replace")
        try:
            j = json.loads(msg); j = j[0] if isinstance(j, list) and j else j
            err = j.get("error") if isinstance(j, dict) else None
            if isinstance(err, dict) and err.get("message"): msg = err["message"]
            elif isinstance(err, str): msg = err
        except Exception: pass
        raise RuntimeError(_friendly(e.code, msg, prov, base, model))
    except urllib.error.URLError as e:
        reason = str(e.reason)
        if "CERTIFICATE_VERIFY_FAILED" in reason:
            raise RuntimeError("Secure connection to the AI service failed (certificate check). Your college network or antivirus is inspecting HTTPS traffic. "
                               "Ask IT to allow " + url.split('/')[2] + ", or run the server on a network without HTTPS inspection (e.g. a mobile hotspot) to confirm.")
        raise RuntimeError(f"Could not reach the AI service ({url.split('/')[2]}): {reason}. Check the internet connection on the server PC, any proxy, and the base URL.")
    except TimeoutError:
        raise RuntimeError("The AI service took too long to reply. Try again, or generate fewer questions at a time.")
    if prov == "anthropic":
        return "".join(b.get("text", "") for b in d.get("content", []) if b.get("type") == "text")
    ch = (d.get("choices") or [{}])[0]
    text = (ch.get("message") or {}).get("content")
    if isinstance(text, list): text = "".join(x.get("text", "") for x in text if isinstance(x, dict))
    if not text:
        raise RuntimeError(f"The AI replied with no text (finish reason: {ch.get('finish_reason') or 'unknown'}). "
                           "If it says 'length', the model used its whole budget on thinking — choose a 'flash' model and try again.")
    return text


def extract_json(text):
    m = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.S)
    s = m.group(1) if m else text[text.find("{"): text.rfind("}") + 1]
    if not s: raise ValueError("The AI reply did not contain JSON.")
    return json.loads(s)


def _clean(s):
    return judge.norm(str(s or "")) + ("\n" if s else "")


def verify(spec, large_tests=3, time_limit=2):
    """Run the AI's generator and reference solutions in the judge. Returns (problem, report_lines, verified)."""
    rep = []
    need = ["title", "statement", "input_format", "output_format", "sample_inputs", "solution_python"]
    miss = [k for k in need if not spec.get(k)]
    if miss: raise ValueError("AI reply is missing: " + ", ".join(miss))
    samples = [_clean(x) for x in spec.get("sample_inputs", [])][:3]
    edges = [_clean(x) for x in spec.get("test_inputs", [])][:20]
    large = []
    if spec.get("generator_python") and large_tests > 0:
        g = judge.judge("python", spec["generator_python"], [{"i": str(1000 + k), "o": None} for k in range(large_tests)], 5, stop_on_tle=1, out_limit=judge.MAX_OUT)
        if g["verdict"] == "CE":
            rep.append("Generator did not compile: " + (g.get("compile_error") or "")[:300])
        else:
            for k, r in enumerate(g["results"]):
                if r["v"] == "OK" and r["out"].strip():
                    if len(r["out"]) <= 1_000_000: large.append(r["out"])
                    else: rep.append(f"Large test {k + 1} skipped: input over 1 MB")
                else: rep.append(f"Generator failed for seed {1000 + k}: {r['v']} {r['err'][:150]}")
    allin, seen = [], set()
    for kind, arr in (("sample", samples), ("edge", edges), ("large", large)):
        for x in arr:
            if x.strip() and x not in seen: seen.add(x); allin.append((kind, x))
    if not any(k == "sample" for k, _ in allin): raise ValueError("No usable sample input.")
    py = judge.judge("python", spec["solution_python"], [{"i": x, "o": None} for _, x in allin], max(time_limit, 3), stop_on_tle=2, out_limit=judge.MAX_OUT)
    if py["verdict"] == "CE": raise ValueError("Python reference solution has an error: " + (py.get("compile_error") or "")[:300])
    outs = []
    for (kind, x), r in zip(allin, py["results"]):
        outs.append(judge.norm(r["out"]) if r["v"] == "OK" else None)
        if r["v"] != "OK": rep.append(f"Python solution failed on a {kind} test: {r['v']} {r['err'][:150]}")
    agree, cpp_ok = None, False
    if spec.get("solution_cpp"):
        cp = judge.judge("cpp", spec["solution_cpp"], [{"i": x, "o": None} for _, x in allin], time_limit, stop_on_tle=2, out_limit=judge.MAX_OUT)
        if cp["verdict"] == "CE":
            rep.append("C++ reference did not compile: " + (cp.get("compile_error") or "")[:300])
        else:
            cpp_ok = True; agree = 0
            for i, ((kind, x), r) in enumerate(zip(allin, cp["results"])):
                if r["v"] != "OK": rep.append(f"C++ solution {r['v']} on a {kind} test (time {r['ms']} ms)")
                elif outs[i] is None: outs[i] = judge.norm(r["out"]); rep.append(f"Used C++ output for a {kind} test where Python failed")
                elif judge.norm(r["out"]) == outs[i]: agree += 1
                else: rep.append(f"Python and C++ outputs DIFFER on a {kind} test — check this question carefully")
            slow = max([r["ms"] or 0 for r in cp["results"]] or [0])
            rep.append(f"C++ reference slowest test: {slow} ms (limit {time_limit * 1000:.0f} ms)")
    tests = [{"i": x, "o": o, "s": 1 if kind == "sample" else 0} for (kind, x), o in zip(allin, outs) if o is not None and o != ""]
    nsamp = sum(t["s"] for t in tests); nhid = len(tests) - nsamp
    if nsamp == 0 or nhid == 0: raise ValueError("Could not build both sample and hidden tests from the AI output.")
    verified = cpp_ok and agree == len(allin) and not any("failed" in x or "DIFFER" in x for x in rep)
    rep.insert(0, f"{nsamp} sample + {nhid} hidden tests ({len(large)} large random). " + (f"Python and C++ agree on {agree}/{len(allin)} tests." if agree is not None else "No C++ cross-check."))
    diff = spec.get("difficulty") if spec.get("difficulty") in ("Easy", "Medium", "Hard") else "Medium"
    prob = {"title": str(spec["title"])[:150], "topic": str(spec.get("topic") or "General")[:60], "difficulty": diff,
            "statement": spec["statement"], "input_format": spec["input_format"], "output_format": spec["output_format"],
            "constraints": spec.get("constraints", ""), "time_limit": time_limit, "points": {"Easy": 10, "Medium": 20, "Hard": 30}[diff], "tests": tests,
            "meta": {"hints": [str(h) for h in (spec.get("hints") or [])][:3], "approach": spec.get("approach", ""),
                     "solutions": {"python": spec.get("solution_python", ""), "cpp": spec.get("solution_cpp", "")}}}
    return prob, rep, verified
