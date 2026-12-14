"""Builds seed/packs/uma_dump_pack.json from uma_part1..3 (trainer's question dump, de-duplicated)."""
import json, random, sys, time
sys.path.insert(0, __import__('os').path.dirname(__file__))
import uma_lib, uma_part1, uma_part2, uma_part3
from uma_lib import P
PTS = {"Easy": 10, "Medium": 20, "Hard": 30}
out = []; titles = set(); slow = []
for k, p in enumerate(P):
    assert p["title"] not in titles, p["title"]; titles.add(p["title"])
    r = random.Random(424242 + k)
    if p["brute"]:
        sm = p["small"] or p["gen"]
        for _ in range(200):
            x = sm(r, False); a, b = p["sol"](x).strip(), p["brute"](x).strip()
            assert a == b, (p["title"], x, a, b)
    tests = []; seen = set()
    for sx in p["samples"]:
        tests.append({"i": sx, "o": p["sol"](sx), "s": 1}); seen.add(sx)
    tries = 0
    while len(tests) < p["ntests"] and tries < 400:
        tries += 1; x = p["gen"](r, False)
        if x in seen and p["inf"] != "No input.": continue
        seen.add(x); tests.append({"i": x, "o": p["sol"](x), "s": 0})
    if not any(t["s"] for t in tests): tests[0]["s"] = 1
    if p["big"]:
        x = p["gen"](r, True); t0 = time.time(); o = p["sol"](x); dt = time.time() - t0
        if dt > 1.0: slow.append((p["title"], round(dt, 2)))
        tests.append({"i": x, "o": o, "s": 0})
    if not any(not t["s"] for t in tests):
        x = p["gen"](r, False); tests.append({"i": x, "o": p["sol"](x), "s": 0})
    for t in tests: assert t["o"].strip() != "", (p["title"], t["i"][:80])
    out.append({"title": p["title"], "topic": p["topic"], "subtopic": p["sub"], "difficulty": p["diff"], "statement": p["st"], "input_format": p["inf"],
                "output_format": p["outf"], "constraints": p["cons"], "time_limit": p["tl"], "points": PTS[p["diff"]], "practice": 1, "tier": p["tier"], "tests": tests,
                "meta": {"hints": p["hints"], "approach": p["approach"], "solutions": {}, "subtopic": p["sub"], "source": {"by": "Uma Overall Coding Dump Question Bank", "tier": p["tier"]}}})
json.dump(out, open(sys.argv[1], "w"))
from collections import Counter
print(len(out), "questions;", dict(Counter(q["topic"] for q in out)), dict(Counter(q["difficulty"] for q in out)))
print("brute-checked:", sum(1 for p in P if p["brute"]), " slow refs:", slow)
