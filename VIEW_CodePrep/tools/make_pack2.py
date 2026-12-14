"""Builds seed/packs/weekly_pack_2.json: 30 more questions (10 per hiring tier) with a weekly release schedule.
Each reference solution is cross-checked against an independent brute force on random small inputs."""
import random, json, sys, heapq, bisect
from collections import Counter, defaultdict, deque
from itertools import permutations, combinations, product
from functools import lru_cache

P = []
def add(tier, title, topic, diff, st, inf, outf, cons, samples, gen, sol, brute, small, hints, approach, tl=2):
    P.append(dict(tier=tier, title=title, topic=topic, diff=diff, st=st, inf=inf, outf=outf, cons=cons, samples=samples, gen=gen,
                  sol=sol, brute=brute, small=small, hints=hints, approach=approach, tl=tl))
T = lambda s: s.split()
MOD = 10**9 + 7
def arr(r, n, lo, hi): return " ".join(str(r.randint(lo, hi)) for _ in range(n))

# =============================================================== Tier 1 · service, standard roles
NOTES = [2000, 500, 200, 100, 50, 20, 10, 5, 2, 1]
def s_notes(s):
    a = int(s); c = 0
    for n in NOTES: c += a // n; a %= n
    return str(c)
def b_notes(s):
    a = int(s); dp = [0] + [10**9] * a
    for v in range(1, a + 1): dp[v] = min(dp[v - n] + 1 for n in NOTES if n <= v)
    return str(dp[a])
add("service-basic", "ATM Note Counter", "Greedy", "Easy",
    "An ATM holds notes of ₹2000, ₹500, ₹200, ₹100, ₹50, ₹20, ₹10, ₹5, ₹2 and ₹1 in unlimited quantity. Find the minimum number of notes needed to pay exactly ₹A.\nSample 1: 2750 = 2000 + 500 + 200 + 50 needs 4 notes.",
    "A single integer A.", "Print the minimum number of notes.", "1 <= A <= 10^9",
    ["2750", "9"], lambda r, big: str(r.randint(10**8, 10**9) if big else r.randint(1, 5000)), s_notes, b_notes,
    lambda r: str(r.randint(1, 3000)),
    ["Which note would you hand over first to keep the count small?", "For this set of Indian notes, always taking the largest note that fits is optimal.", "Use integer division and remainder for each note value from largest to smallest."],
    "Greedy: count += A // note, A %= note for notes in decreasing order. This note system is canonical, so greedy is optimal. O(10).")

def s_droot(s):
    d = s.strip(); t = sum(map(int, d))
    return "0" if t == 0 else str(1 + (t - 1) % 9)
def b_droot(s):
    d = s.strip()
    while len(d) > 1: d = str(sum(map(int, d)))
    return d
add("service-basic", "Digital Root of a Huge Number", "Math", "Easy",
    "The digital root of a number is obtained by repeatedly adding its digits until a single digit remains. The number can have up to 100000 digits, so it does not fit in any integer type. Print its digital root.\nSample 1: 98765 → 9+8+7+6+5 = 35 → 3+5 = 8.",
    "A single line: the number N (no leading zeros unless N is 0).", "Print the digital root.", "1 <= number of digits <= 10^5",
    ["98765", "0"], lambda r, big: str(r.randint(1, 9)) + "".join(r.choice("0123456789") for _ in range(99999 if big else r.randint(0, 12))),
    s_droot, b_droot, lambda r: str(r.randint(0, 10**9)),
    ["Read the number as a string, not as an integer.", "After one round of digit sums, the value is small enough for any integer type.", "Shortcut: for a non-zero number the digital root is 1 + (digit sum - 1) mod 9."],
    "Sum the digits of the string, then apply the mod-9 rule (or repeat summing). O(number of digits).")

def s_pref(s):
    t = T(s); n, q = int(t[0]), int(t[1]); a = list(map(int, t[2:2 + n])); p = [0]
    for x in a: p.append(p[-1] + x)
    out = []; k = 2 + n
    for _ in range(q):
        l, r_ = int(t[k]), int(t[k + 1]); k += 2; out.append(str(p[r_] - p[l - 1]))
    return "\n".join(out)
def b_pref(s):
    t = T(s); n, q = int(t[0]), int(t[1]); a = list(map(int, t[2:2 + n])); out = []; k = 2 + n
    for _ in range(q):
        l, r_ = int(t[k]), int(t[k + 1]); k += 2; out.append(str(sum(a[l - 1:r_])))
    return "\n".join(out)
def g_pref(r, big):
    n = 50000 if big else r.randint(1, 8); q = 50000 if big else r.randint(1, 6); qs = []
    for _ in range(q):
        l = r.randint(1, n); qs.append(f"{l} {r.randint(l, n)}")
    return f"{n} {q}\n{arr(r, n, -10**9, 10**9) if big else arr(r, n, -9, 9)}\n" + "\n".join(qs)
add("service-basic", "Monthly Sales Report Queries", "Arrays", "Easy",
    "A shop recorded its sales for N days. The manager asks Q questions, each of the form 'total sales from day L to day R (inclusive)'. Answer every question.",
    "First line: N and Q. Second line: N integers (sales, may be negative for returns). Next Q lines: L R.", "Print Q lines, one answer each.",
    "1 <= N, Q <= 10^5, |sales| <= 10^9, 1 <= L <= R <= N",
    ["5 3\n10 20 30 40 50\n1 3\n2 5\n4 4", "1 1\n-5\n1 1"], g_pref, s_pref, b_pref, lambda r: g_pref(r, False),
    ["Adding up the range for every question is O(N) each — too slow for 10^5 questions.", "Precompute P[i] = sales of days 1..i.", "Answer = P[R] - P[L-1]. Use 64-bit integers."],
    "Prefix sums, each query O(1). Sums reach 10^14, so use long long / long. O(N + Q).")

def s_run(s):
    w = s.strip(); best = cur = 1; bc = w[0]
    for i in range(1, len(w)):
        cur = cur + 1 if w[i] == w[i - 1] else 1
        if cur > best: best, bc = cur, w[i]
    return f"{bc} {best}"
def b_run(s):
    w = s.strip(); best = (0, "")
    for i in range(len(w)):
        j = i
        while j < len(w) and w[j] == w[i]: j += 1
        if j - i > best[0]: best = (j - i, w[i])
    return f"{best[1]} {best[0]}"
add("service-basic", "Longest Streak in Attendance", "Strings", "Easy",
    "A student's attendance is a string of letters, one per day (for example P = present, A = absent, L = leave). Find the longest run of the same letter on consecutive days. Print that letter and the length. If several runs have the same maximum length, print the one that occurs first.\nSample 1: PPAPPPLL → the longest run is PPP, so print 'P 3'.",
    "A single string S of uppercase letters.", "Print the letter and the run length separated by a space.", "1 <= |S| <= 10^5",
    ["PPAPPPLL", "A"], lambda r, big: "".join(r.choice("PPPAL") for _ in range(100000 if big else r.randint(1, 15))),
    s_run, b_run, lambda r: "".join(r.choice("PA") for _ in range(r.randint(1, 10))),
    ["Walk through the string once, keeping the length of the current run.", "When the letter changes, the current run restarts at 1.", "Update the best only when the current run is strictly longer, so the first longest run is kept."],
    "Single pass counting the current run; update best on a strictly greater length. O(|S|).")

def s_sortst(s):
    lines = s.strip().split("\n"); n = int(lines[0]); rows = [l.split() for l in lines[1:1 + n]]
    rows.sort(key=lambda x: (-int(x[1]), x[0]))
    return "\n".join(f"{a} {b}" for a, b in rows)
def b_sortst(s):
    lines = s.strip().split("\n"); n = int(lines[0]); rows = [l.split() for l in lines[1:1 + n]]
    for i in range(n):           # selection sort with the explicit rule
        for j in range(i + 1, n):
            a, b = rows[i], rows[j]
            if int(b[1]) > int(a[1]) or (int(b[1]) == int(a[1]) and b[0] < a[0]): rows[i], rows[j] = rows[j], rows[i]
    return "\n".join(f"{a} {b}" for a, b in rows)
NAMES = ["Ananya", "Bhavya", "Charitha", "Deepika", "Divya", "Harini", "Keerthi", "Lahari", "Meghana", "Navya", "Pooja", "Sravya", "Tejaswi", "Vaishnavi", "Yamini"]
def g_sortst(r, big):
    n = 50000 if big else r.randint(1, 8)
    names = [r.choice(NAMES) + (str(r.randint(1, 999)) if big else r.choice(["", "", "A", "B"])) for _ in range(n)]
    return f"{n}\n" + "\n".join(f"{nm} {r.randint(0, 100)}" for nm in names)
add("service-basic", "Merit List", "Sorting", "Easy",
    "Prepare a merit list of N students. Sort by marks in decreasing order; students with equal marks are listed in alphabetical order of name (dictionary order, uppercase before lowercase as in ASCII).",
    "First line: N. Next N lines: name and marks (name has no spaces).", "Print N lines: name and marks in merit order.", "1 <= N <= 5*10^4, 0 <= marks <= 100, name length <= 20",
    ["4\nSravya 87\nAnanya 92\nBhavya 87\nDivya 60", "1\nPooja 0"], g_sortst, s_sortst, b_sortst, lambda r: g_sortst(r, False),
    ["You need a sort with two keys.", "Primary key: marks, largest first. Secondary key: name, smallest first.", "Use a custom comparator (C++ sort with lambda, Java Comparator, Python key=(-marks, name))."],
    "Sort with key (−marks, name). In C, use qsort with strcmp for ties. O(N log N).")

def s_binpal(s):
    b = bin(int(s))[2:]; return "YES" if b == b[::-1] else "NO"
def b_binpal(s):
    n = int(s); bits = []
    while n: bits.append(n & 1); n >>= 1
    return "YES" if bits == bits[::-1] else "NO"
add("service-basic", "Binary Palindrome", "Bit Manipulation", "Easy",
    "Given a positive integer N, check whether its binary representation (without leading zeros) reads the same forwards and backwards.\nSample 1: 9 is 1001 in binary → YES.",
    "A single integer N.", "Print YES or NO.", "1 <= N <= 10^18",
    ["9", "10"], lambda r, big: str(r.choice([r.randint(1, 10**18), int((lambda h: h + h[::-1])(bin(r.randint(1, 2**29))[2:]), 2)])),
    s_binpal, b_binpal, lambda r: str(r.randint(1, 5000)),
    ["Extract the bits with N % 2 and N / 2 (or N & 1 and N >> 1).", "Store the bits, then compare the list with its reverse.", "Use a 64-bit type: 10^18 does not fit in a 32-bit int."],
    "Collect bits (LSB first) and check whether the list is a palindrome. O(log N).")

def s_wdist(s):
    t = T(s); n, k = int(t[0]), int(t[1]); a = t[2:2 + n]; c = Counter(a[:k]); out = [len(c)]
    for i in range(k, n):
        c[a[i]] += 1; c[a[i - k]] -= 1
        if c[a[i - k]] == 0: del c[a[i - k]]
        out.append(len(c))
    return " ".join(map(str, out))
def b_wdist(s):
    t = T(s); n, k = int(t[0]), int(t[1]); a = t[2:2 + n]
    return " ".join(str(len(set(a[i:i + k]))) for i in range(n - k + 1))
def g_wdist(r, big):
    n = 100000 if big else r.randint(1, 10); k = r.randint(1, n) if not big else r.randint(1000, 5000)
    return f"{n} {k}\n" + arr(r, n, 1, 3000 if big else 5)
add("service-basic", "Distinct Products in Every Window", "Hashing", "Medium",
    "A supermarket logs the product ID of every sale in order. For every window of K consecutive sales, print how many distinct product IDs it contains.\nSample 1: IDs 1 2 1 3 4 2 3 with K = 4 → windows give 3 4 4 3.",
    "First line: N and K. Second line: N integers.", "Print N-K+1 numbers separated by spaces.", "1 <= K <= N <= 10^5, 1 <= ID <= 10^9",
    ["7 4\n1 2 1 3 4 2 3", "3 3\n5 5 5"], g_wdist, s_wdist, b_wdist, lambda r: g_wdist(r, False),
    ["Rebuilding a set for every window is O(N·K).", "When the window slides, one element enters and one leaves.", "Keep a frequency map; the number of keys with non-zero count is the answer."],
    "Sliding window with a hash map of counts; remove a key when its count drops to 0. O(N).")

def s_diag(s):
    t = T(s); n = int(t[0]); a = list(map(int, t[1:1 + n * n]))
    return str(abs(sum(a[i * n + i] for i in range(n)) - sum(a[i * n + n - 1 - i] for i in range(n))))
def b_diag(s):
    t = T(s); n = int(t[0]); m = [list(map(int, t[1 + i * n:1 + (i + 1) * n])) for i in range(n)]
    d1 = d2 = 0
    for i in range(n):
        for j in range(n):
            if i == j: d1 += m[i][j]
            if i + j == n - 1: d2 += m[i][j]
    return str(abs(d1 - d2))
def g_diag(r, big):
    n = 300 if big else r.randint(1, 5)
    return f"{n}\n" + "\n".join(arr(r, n, -10**6, 10**6) if big else arr(r, n, -9, 9) for _ in range(n))
add("service-basic", "Diagonal Difference", "Matrix", "Easy",
    "Given an N x N matrix, print the absolute difference between the sum of its main diagonal (top-left to bottom-right) and the sum of its other diagonal (top-right to bottom-left).",
    "First line: N. Next N lines: N integers each.", "Print the absolute difference.", "1 <= N <= 500, |a[i][j]| <= 10^6",
    ["3\n11 2 4\n4 5 6\n10 8 -12", "1\n7"], g_diag, s_diag, b_diag, lambda r: g_diag(r, False),
    ["The main diagonal has cells where row == column.", "The other diagonal has cells where row + column == N - 1.", "One loop over i is enough: add a[i][i] and a[i][N-1-i]."],
    "Single loop summing a[i][i] and a[i][n-1-i]; print |d1 - d2|. O(N) after reading input.")

def s_rld(s):
    w = s.strip(); out = []; i = 0
    while i < len(w):
        ch = w[i]; i += 1; j = i
        while j < len(w) and w[j].isdigit(): j += 1
        out.append(ch * int(w[i:j])); i = j
    return "".join(out)
def b_rld(s):
    import re
    return "".join(c * int(n) for c, n in re.findall(r"([a-zA-Z])(\d+)", s.strip()))
def g_rld(r, big):
    k = 2000 if big else r.randint(1, 6)
    return "".join(r.choice("abcdefgxyzABC") + str(r.randint(1, 99 if big else 12)) for _ in range(k))
add("service-basic", "Decompress the Message", "Strings", "Easy",
    "A message was compressed by writing each letter followed by how many times it repeats, for example 'a3b2c10'. Decompress it.\nSample 1: a3b2 → aaabb.",
    "A single string: letter, count, letter, count, … (counts have no leading zeros).", "Print the decompressed string.", "Output length <= 2*10^5, 1 <= each count <= 99",
    ["a3b2", "z12"], g_rld, s_rld, b_rld, lambda r: g_rld(r, False),
    ["Counts can have more than one digit (e.g. c10).", "After reading a letter, keep reading digits until the next letter.", "Build the result with a StringBuilder / string append, not repeated string concatenation in a loop of loops."],
    "Parse letter then a multi-digit number; append the letter that many times. O(output length).")

def s_spw(s):
    w = s.strip(); need = 0
    for chars in ("abcdefghijklmnopqrstuvwxyz", "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "0123456789", "!@#$%^&*()-+"):
        if not any(c in chars for c in w): need += 1
    return str(max(need, 8 - len(w)))
def b_spw(s):
    w = s.strip()
    for add_ in range(0, 9):
        miss = sum(1 for chars in ("abcdefghijklmnopqrstuvwxyz", "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "0123456789", "!@#$%^&*()-+") if not any(c in chars for c in w))
        if add_ >= miss and len(w) + add_ >= 8: return str(add_)
add("service-basic", "Strong Password", "Strings", "Easy",
    "A portal accepts a password only if it has at least 8 characters and contains at least one lowercase letter, one uppercase letter, one digit and one special character from !@#$%^&*()-+. Given a password, find the minimum number of characters that must be ADDED to make it acceptable.\nSample 1: 'Ab1' needs one special character and 8 characters in total → add 5.",
    "A single string with no spaces.", "Print the minimum number of characters to add.", "1 <= length <= 100",
    ["Ab1", "#Vignan2026"], lambda r, big: "".join(r.choice("abcXYZ0129!@") for _ in range(100 if big else r.randint(1, 12))),
    s_spw, b_spw, lambda r: "".join(r.choice("aB3#") for _ in range(r.randint(1, 9))),
    ["Count how many of the four character types are missing.", "Each added character can fix one missing type and also increases the length.", "Answer = max(missing types, 8 - length)."],
    "Count missing categories m; the answer is max(m, 8 − len) because every added character fixes at most one category. O(length).")

# =============================================================== Tier 2 · specialist / digital roles
def s_swap1(s):
    t = T(s); n = int(t[0]); a = list(map(int, t[1:1 + n])); k = sum(a)
    if k == 0: return "0"
    z = k - sum(a[:k]); best = z
    for i in range(k, n):
        z += (a[i] == 0) - (a[i - k] == 0); best = min(best, z)
    return str(best)
def b_swap1(s):
    t = T(s); n = int(t[0]); a = tuple(map(int, t[1:1 + n])); k = sum(a)
    def grouped(x):
        st = "".join(map(str, x)).strip("0"); return "0" not in st
    if grouped(a): return "0"
    seen = {a}; q = deque([(a, 0)])
    while q:
        x, d = q.popleft()
        for i in range(n):
            for j in range(i + 1, n):
                if x[i] != x[j]:
                    y = list(x); y[i], y[j] = y[j], y[i]; y = tuple(y)
                    if y not in seen:
                        if grouped(y): return str(d + 1)
                        seen.add(y); q.append((y, d + 1))
add("service-advanced", "Seat the Team Together", "Arrays", "Medium",
    "A row of N seats is given as 0s and 1s, where 1 means a team member is sitting there. In one swap, any two seats can exchange their occupants. Find the minimum number of swaps needed so that all team members sit in consecutive seats.\nSample 1: 1 0 1 0 1 → one swap gives 1 1 1 0 0 (or 0 1 1 1 0).",
    "First line: N. Second line: N values (0 or 1).", "Print the minimum number of swaps.", "1 <= N <= 2*10^5",
    ["5\n1 0 1 0 1", "4\n0 0 0 0"], lambda r, big: (lambda n: f"{n}\n" + arr(r, n, 0, 1))(200000 if big else r.randint(5, 16)),
    s_swap1, b_swap1, lambda r: (lambda n: f"{n}\n" + arr(r, n, 0, 1))(r.randint(1, 8)),
    ["Let K be the number of 1s. The final group occupies some window of K seats.", "For a fixed window, the swaps needed = number of 0s inside it.", "Slide a window of size K and track the minimum count of zeros."],
    "Window of length K = total ones; the answer is the minimum number of zeros in any such window (each swap brings in one 1). O(N).")

def s_divk(s):
    t = T(s); n, k = int(t[0]), int(t[1]); a = list(map(int, t[2:2 + n])); c = defaultdict(int); c[0] = 1; p = res = 0
    for x in a:
        p = (p + x) % k; res += c[p]; c[p] += 1
    return str(res)
def b_divk(s):
    t = T(s); n, k = int(t[0]), int(t[1]); a = list(map(int, t[2:2 + n])); res = 0
    for i in range(n):
        sm = 0
        for j in range(i, n):
            sm += a[j]; res += sm % k == 0
    return str(res)
add("service-advanced", "Delivery Batches Divisible by K", "Hashing", "Medium",
    "A courier hub records the number of parcels in N consecutive deliveries (negative numbers are returns). Count the contiguous stretches of deliveries whose total is divisible by K.\nSample 1: 4 5 0 -2 -3 1 with K = 5 → 7 stretches.",
    "First line: N and K. Second line: N integers.", "Print the count.", "1 <= N <= 2*10^5, 1 <= K <= 10^4, |a[i]| <= 10^4",
    ["6 5\n4 5 0 -2 -3 1", "1 3\n2"], lambda r, big: (lambda n: f"{n} {r.randint(1, 10000 if big else 6)}\n" + (arr(r, n, -10**4, 10**4) if big else arr(r, n, -6, 6)))(100000 if big else r.randint(1, 10)),
    s_divk, b_divk, lambda r: (lambda n: f"{n} {r.randint(1, 5)}\n" + arr(r, n, -5, 5))(r.randint(1, 8)),
    ["The sum of a stretch (i, j] is prefix[j] - prefix[i].", "It is divisible by K exactly when prefix[j] and prefix[i] have the same remainder mod K.", "Count remainders in a hash map. Careful: in C/C++/Java, % can be negative — normalise with ((x % K) + K) % K."],
    "Prefix remainders with a frequency table: add count[rem] before incrementing it; start with count[0] = 1. Use 64-bit for the answer. O(N).")

def s_rot(s):
    t = T(s); n, q = int(t[0]), int(t[1]); a = list(map(int, t[2:2 + n])); out = []
    lo, hi = 0, n - 1
    while lo < hi:
        m = (lo + hi) // 2
        if a[m] > a[hi]: lo = m + 1
        else: hi = m
    piv = lo; b = a[piv:] + a[:piv]
    for x in map(int, t[2 + n:2 + n + q]):
        i = bisect.bisect_left(b, x)
        out.append(str((i + piv) % n) if i < n and b[i] == x else "-1")
    return " ".join(out)
def b_rot(s):
    t = T(s); n, q = int(t[0]), int(t[1]); a = list(map(int, t[2:2 + n]))
    return " ".join(str(a.index(x)) if x in a else "-1" for x in map(int, t[2 + n:2 + n + q]))
def g_rot(r, big):
    n = 50000 if big else r.randint(1, 8); a = sorted(r.sample(range(-10**9, 10**9) if big else range(-20, 20), n)); k = r.randint(0, n - 1); a = a[k:] + a[:k]
    q = 50000 if big else r.randint(1, 6)
    qs = [r.choice(a) if r.random() < 0.6 else r.randint(-10**9, 10**9) if big else r.randint(-22, 22) for _ in range(q)]
    return f"{n} {q}\n" + " ".join(map(str, a)) + "\n" + " ".join(map(str, qs))
add("service-advanced", "Search in a Rotated Price List", "Searching", "Medium",
    "A sorted list of N distinct prices was rotated at an unknown point (for example 10 20 30 40 50 became 40 50 10 20 30). Answer Q queries: for each price, print its 0-based position in the rotated list, or -1 if it is not present.",
    "First line: N and Q. Second line: the N rotated prices. Third line: Q query prices.", "Print Q answers separated by spaces.", "1 <= N, Q <= 10^5, |price| <= 10^9, prices distinct",
    ["5 3\n40 50 10 20 30\n10 50 35", "1 1\n7\n7"], g_rot, s_rot, b_rot, lambda r: g_rot(r, False),
    ["A linear scan per query is O(N·Q) — too slow.", "Find the rotation point (index of the minimum) with binary search.", "Then binary search the correct sorted half for each query. Total O((N + Q) log N)... or O(Q log N) after the pivot."],
    "Binary search for the pivot (minimum), then binary search in the virtual sorted array with index (i + pivot) % N. O(log N) per query.")

def s_kth(s):
    t = T(s); n, k = int(t[0]), int(t[1]); h = []; out = []
    for x in map(int, t[2:2 + n]):
        if len(h) < k: heapq.heappush(h, x)
        elif x > h[0]: heapq.heapreplace(h, x)
        out.append(str(h[0]) if len(h) == k else "-1")
    return " ".join(out)
def b_kth(s):
    t = T(s); n, k = int(t[0]), int(t[1]); a = list(map(int, t[2:2 + n])); out = []
    for i in range(n):
        b = sorted(a[:i + 1], reverse=True); out.append(str(b[k - 1]) if len(b) >= k else "-1")
    return " ".join(out)
add("service-advanced", "Live Leaderboard: K-th Highest Score", "Sorting", "Medium",
    "Scores arrive one by one during a coding contest. After each new score, print the K-th highest score seen so far, or -1 if fewer than K scores have arrived.\nSample 1: K = 3, scores 10 5 30 20 → -1 -1 5 10.",
    "First line: N and K. Second line: N scores in arrival order.", "Print N answers separated by spaces.", "1 <= K <= N <= 2*10^5, 0 <= score <= 10^9",
    ["4 3\n10 5 30 20", "3 1\n7 3 9"], lambda r, big: (lambda n: f"{n} {r.randint(1, n if not big else 1000)}\n" + (arr(r, n, 0, 10**9) if big else arr(r, n, 0, 9)))(100000 if big else r.randint(1, 10)),
    s_kth, b_kth, lambda r: (lambda n: f"{n} {r.randint(1, n)}\n" + arr(r, n, 0, 6))(r.randint(1, 8)),
    ["Sorting after every score is O(N² log N).", "You only need the K largest scores, and among them the smallest.", "Keep a min-heap of size K: its top is the K-th highest (C++ priority_queue with greater<>, Java PriorityQueue, Python heapq)."],
    "Min-heap of the K largest values; push, and pop when size exceeds K. The heap top is the answer. O(N log K).")

def s_paths(s):
    t = T(s); r_, c_ = int(t[0]), int(t[1]); g = t[2:2 + r_]; dp = [0] * c_
    for i in range(r_):
        for j in range(c_):
            if g[i][j] == "#": dp[j] = 0
            elif i == 0 and j == 0: dp[j] = 1
            else: dp[j] = (dp[j] + (dp[j - 1] if j else 0)) % MOD
    return str(dp[-1])
def b_paths(s):
    t = T(s); r_, c_ = int(t[0]), int(t[1]); g = t[2:2 + r_]
    @lru_cache(None)
    def f(i, j):
        if i >= r_ or j >= c_ or g[i][j] == "#": return 0
        if (i, j) == (r_ - 1, c_ - 1): return 1
        return f(i + 1, j) + f(i, j + 1)
    return str(f(0, 0) % MOD)
def g_paths(r, big):
    R, C = (1000, 1000) if big else (r.randint(1, 6), r.randint(1, 6)); p = 0.08 if big else 0.25
    g = [["#" if r.random() < p else "." for _ in range(C)] for _ in range(R)]
    if big or r.random() < 0.85: g[0][0] = g[R - 1][C - 1] = "."
    return f"{R} {C}\n" + "\n".join("".join(row) for row in g)
add("service-advanced", "Robot in a Warehouse", "Dynamic Programming", "Medium",
    "A robot starts at the top-left cell of an R x C warehouse grid and must reach the bottom-right cell, moving only right or down. Cells with '#' are blocked by racks. Count the number of different paths, modulo 1000000007. (If the start or the end is blocked, the answer is 0.)",
    "First line: R and C. Next R lines: a string of C characters ('.' free, '#' blocked).", "Print the number of paths modulo 1000000007.", "1 <= R, C <= 1000",
    ["3 3\n...\n.#.\n...", "2 2\n.#\n#."], g_paths, s_paths, b_paths, lambda r: g_paths(r, False),
    ["Ways to reach a cell = ways to reach the cell above + ways to reach the cell on the left.", "A blocked cell has 0 ways.", "One row of DP is enough; take every addition modulo 10^9+7."],
    "Grid DP dp[i][j] = dp[i-1][j] + dp[i][j-1] (0 on '#'), rolled into a 1-D array. O(R·C).")

def lps_full(w):
    n = len(w); dp = [[0] * n for _ in range(n)]
    for i in range(n - 1, -1, -1):
        dp[i][i] = 1
        for j in range(i + 1, n):
            dp[i][j] = (dp[i + 1][j - 1] + 2) if w[i] == w[j] else max(dp[i + 1][j], dp[i][j - 1])
    return dp[0][n - 1]
def b_lps(s):
    w = s.strip(); n = len(w); best = 0
    for m in range(1, 1 << n):
        x = "".join(w[i] for i in range(n) if m >> i & 1)
        if x == x[::-1]: best = max(best, len(x))
    return str(best)
add("service-advanced", "Longest Palindromic Subsequence", "Dynamic Programming", "Hard",
    "Given a string, find the length of its longest subsequence that is a palindrome. (A subsequence keeps the order of characters but may skip some.)\nSample 1: 'bbbab' → 'bbbb' has length 4.",
    "A single lowercase string S.", "Print the length.", "1 <= |S| <= 2000",
    ["bbbab", "cbbd"], lambda r, big: "".join(r.choice("abcde"[:r.randint(1, 5)] if not big else "abcdefghij") for _ in range(2000 if big else r.randint(1, 12))),
    lambda s: str(lps_full(s.strip())), b_lps, lambda r: "".join(r.choice("abc") for _ in range(r.randint(1, 11))),
    ["Think about the first and last characters of the range S[i..j].", "If they match, both can be in the palindrome: 2 + answer(i+1, j-1). Otherwise drop one of them.", "Fill dp[i][j] for increasing lengths (or i from right to left). It is also LCS(S, reverse(S))."],
    "Interval DP: dp[i][j] = dp[i+1][j-1] + 2 if S[i]==S[j] else max(dp[i+1][j], dp[i][j-1]). O(N²) time; O(N) memory possible.", tl=2)

def s_merge(s):
    t = T(s); n = int(t[0]); iv = sorted((int(t[1 + 2 * i]), int(t[2 + 2 * i])) for i in range(n)); out = []
    for a, b in iv:
        if out and a <= out[-1][1]: out[-1][1] = max(out[-1][1], b)
        else: out.append([a, b])
    return f"{len(out)}\n" + "\n".join(f"{a} {b}" for a, b in out)
def b_merge(s):
    t = T(s); n = int(t[0]); cov = set()
    for i in range(n):
        a, b = int(t[1 + 2 * i]), int(t[2 + 2 * i]); cov.update(range(2 * a, 2 * b + 1))
    pts = sorted(cov); out = []
    for p in pts:
        if out and p == out[-1][1] + 1: out[-1][1] = p
        else: out.append([p, p])
    return f"{len(out)}\n" + "\n".join(f"{a // 2} {b // 2}" for a, b in out)
def g_merge(r, big):
    n = 50000 if big else r.randint(1, 6); iv = []
    for _ in range(n):
        a = r.randint(0, 10**9 if big else 20); iv.append(f"{a} {a + r.randint(0, 10**4 if big else 5)}")
    return f"{n}\n" + "\n".join(iv)
add("service-advanced", "Merge Meeting Slots", "Sorting", "Medium",
    "A calendar has N booked slots [start, end]. Merge all slots that overlap or touch (a slot ending at 5 and one starting at 5 are merged). Print the merged slots in increasing order.",
    "First line: N. Next N lines: start end (start <= end).", "First line: the number of merged slots M. Next M lines: start end.", "1 <= N <= 10^5, 0 <= start <= end <= 2*10^9",
    ["4\n1 3\n2 6\n8 10\n10 12", "2\n5 5\n1 2"], g_merge, s_merge, b_merge, lambda r: g_merge(r, False),
    ["Sort the slots by start time first.", "Walk through them, keeping the last merged slot.", "If the next start <= last end, extend the end to max(ends); otherwise start a new merged slot."],
    "Sort by start; extend the current interval while next.start <= current.end. Use 64-bit if you add values. O(N log N).")

def s_rot_or(s):
    t = T(s); r_, c_ = int(t[0]), int(t[1]); g = [list(row) for row in t[2:2 + r_]]
    q = deque((i, j) for i in range(r_) for j in range(c_) if g[i][j] == "2"); fresh = sum(row.count("1") for row in g); mins = 0
    while q and fresh:
        for _ in range(len(q)):
            i, j = q.popleft()
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                x, y = i + di, j + dj
                if 0 <= x < r_ and 0 <= y < c_ and g[x][y] == "1": g[x][y] = "2"; fresh -= 1; q.append((x, y))
        mins += 1
    return str(mins if fresh == 0 else -1)
def b_rot_or(s):
    t = T(s); r_, c_ = int(t[0]), int(t[1]); g = [list(row) for row in t[2:2 + r_]]; m = 0
    while True:
        ch = [(i, j) for i in range(r_) for j in range(c_) if g[i][j] == "1" and any(0 <= i + a < r_ and 0 <= j + b < c_ and g[i + a][j + b] == "2" for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
        if not ch: break
        for i, j in ch: g[i][j] = "2"
        m += 1
    return str(m if not any("1" in row for row in g) else -1)
def g_rot_or(r, big):
    R, C = (1000, 1000) if big else (r.randint(1, 5), r.randint(1, 5))
    w = [0.1, 0.85, 0.05] if big else [0.3, 0.5, 0.2]
    return f"{R} {C}\n" + "\n".join("".join(r.choices("012", w)[0] for _ in range(C)) for _ in range(R))
add("service-advanced", "Spreading Rot in a Cold Store", "Graphs", "Medium",
    "A cold-storage room is an R x C grid: '0' empty, '1' fresh fruit box, '2' rotten box. Every minute, each rotten box makes the fresh boxes directly above, below, left and right of it rotten. Find the minimum number of minutes until no fresh box remains, or -1 if some fresh box can never rot.",
    "First line: R and C. Next R lines: a string of C digits.", "Print the number of minutes or -1.", "1 <= R, C <= 1000",
    ["3 3\n211\n110\n011", "1 2\n01"], g_rot_or, s_rot_or, b_rot_or, lambda r: g_rot_or(r, False),
    ["All rotten boxes spread at the same time — start from all of them together.", "This is a multi-source breadth-first search; each BFS level is one minute.", "Count the fresh boxes; if some remain after BFS, print -1."],
    "Multi-source BFS from every '2', processing level by level. O(R·C).")

def s_decode(s):
    w = s.strip(); n = len(w); prev1, prev2 = 1, 0
    for i in range(1, n + 1):
        cur = prev1 if w[i - 1] != "0" else 0
        if i >= 2 and w[i - 2] != "0" and 10 <= int(w[i - 2:i]) <= 26: cur += prev2
        prev2, prev1 = prev1, cur % MOD
    return str(prev1)
def b_decode(s):
    w = s.strip()
    @lru_cache(None)
    def f(i):
        if i == len(w): return 1
        if w[i] == "0": return 0
        r_ = f(i + 1)
        if i + 1 < len(w) and int(w[i:i + 2]) <= 26: r_ += f(i + 2)
        return r_
    return str(f(0) % MOD)
add("service-advanced", "Decode the Secret Code", "Dynamic Programming", "Medium",
    "Letters were encoded as numbers: A=1, B=2, …, Z=26, and the numbers were written together without spaces. Given the digit string, count how many different letter messages it could represent, modulo 1000000007.\nSample 1: '226' → BZ, VF, BBF = 3.",
    "A single string of digits.", "Print the count modulo 1000000007.", "1 <= length <= 10^5",
    ["226", "06"], lambda r, big: "".join(r.choice("1122233456780" if big else "10226") for _ in range(100000 if big else r.randint(1, 10))),
    s_decode, b_decode, lambda r: "".join(r.choice("0123") for _ in range(r.randint(1, 10))),
    ["The last letter used either one digit or two digits.", "A single digit is valid if it is not '0'; a pair is valid if it is between 10 and 26.", "dp[i] = (dp[i-1] if valid single) + (dp[i-2] if valid pair), modulo 10^9+7."],
    "Linear DP with two rolling variables. Zero digits must pair with a previous 1 or 2. O(N).")

def s_pages(s):
    t = T(s); n, m = int(t[0]), int(t[1]); a = list(map(int, t[2:2 + n]))
    if m > n: return "-1"
    def ok(lim):
        cnt, cur = 1, 0
        for x in a:
            if cur + x > lim: cnt += 1; cur = x
            else: cur += x
        return cnt <= m
    lo, hi = max(a), sum(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid): hi = mid
        else: lo = mid + 1
    return str(lo)
def b_pages(s):
    t = T(s); n, m = int(t[0]), int(t[1]); a = list(map(int, t[2:2 + n]))
    if m > n: return "-1"
    best = None
    for cuts in combinations(range(1, n), m - 1):
        b = [0] + list(cuts) + [n]; v = max(sum(a[b[i]:b[i + 1]]) for i in range(m)); best = v if best is None else min(best, v)
    return str(best)
add("service-advanced", "Allocate Books to Students", "Searching", "Hard",
    "N books are arranged in order; book i has P[i] pages. Give the books to M students so that each student gets a contiguous block of at least one book, and every book is given. Minimise the maximum number of pages any student has to read. Print -1 if M > N.\nSample 1: pages 12 34 67 90, M = 2 → [12 34 67] and [90] gives a maximum of 113.",
    "First line: N and M. Second line: N integers.", "Print the minimum possible maximum, or -1.", "1 <= N, M <= 10^5, 1 <= P[i] <= 10^9",
    ["4 2\n12 34 67 90", "2 3\n5 6"], lambda r, big: (lambda n: f"{n} {r.randint(1, n if not big else 1000)}\n" + (arr(r, n, 1, 10**9) if big else arr(r, n, 1, 20)))(100000 if big else r.randint(1, 7)),
    s_pages, b_pages, lambda r: (lambda n: f"{n} {r.randint(1, n + 1)}\n" + arr(r, n, 1, 15))(r.randint(1, 7)),
    ["Guess a limit L on pages per student. Can you check quickly whether L works?", "Greedy check: give books to the current student until adding the next would exceed L.", "Binary search L between max(P) and sum(P). Sums need 64-bit integers."],
    "Binary search on the answer with a greedy feasibility check. O(N log(sum P)).")

# =============================================================== Tier 3 · premium / product roles
def s_topo(s):
    t = T(s); n, m = int(t[0]), int(t[1]); g = [[] for _ in range(n + 1)]; ind = [0] * (n + 1)
    for i in range(m):
        a, b = int(t[2 + 2 * i]), int(t[3 + 2 * i]); g[a].append(b); ind[b] += 1
    h = [v for v in range(1, n + 1) if ind[v] == 0]; heapq.heapify(h); out = []
    while h:
        v = heapq.heappop(h); out.append(v)
        for w in g[v]:
            ind[w] -= 1
            if ind[w] == 0: heapq.heappush(h, w)
    return " ".join(map(str, out)) if len(out) == n else "-1"
def b_topo(s):
    t = T(s); n, m = int(t[0]), int(t[1]); e = [(int(t[2 + 2 * i]), int(t[3 + 2 * i])) for i in range(m)]
    for p in permutations(range(1, n + 1)):
        pos = {v: i for i, v in enumerate(p)}
        if all(pos[a] < pos[b] for a, b in e): return " ".join(map(str, p))
    return "-1"
def g_topo(r, big):
    n = 50000 if big else r.randint(1, 6); m = 100000 if big else r.randint(0, 8); order = list(range(1, n + 1)); r.shuffle(order); pos = {v: i for i, v in enumerate(order)}; e = []
    for _ in range(m):
        a, b = r.randint(1, n), r.randint(1, n)
        if a == b: continue
        if pos[a] > pos[b] and (big or r.random() < 0.85): a, b = b, a
        e.append(f"{a} {b}")
    return f"{n} {len(e)}\n" + "\n".join(e)
add("premium", "Course Plan with Prerequisites", "Graphs", "Hard",
    "There are N courses numbered 1..N and M rules 'a b' meaning course a must be completed before course b. Print an order to take all courses that respects every rule. If several orders are possible, print the lexicographically smallest one (smallest course number first whenever there is a choice). If it is impossible (a cycle of prerequisites), print -1.",
    "First line: N and M. Next M lines: a b.", "Print N course numbers separated by spaces, or -1.", "1 <= N <= 10^5, 0 <= M <= 2*10^5, a != b",
    ["4 3\n1 2\n1 3\n3 2", "2 2\n1 2\n2 1"], g_topo, s_topo, b_topo, lambda r: g_topo(r, False),
    ["This is topological sorting of a directed graph.", "Kahn's algorithm repeatedly takes a course with no remaining prerequisites.", "To get the smallest order, keep the available courses in a min-heap. If fewer than N courses are taken, there is a cycle."],
    "Kahn's algorithm with a min-priority queue over in-degree-zero nodes; output -1 if not all nodes are processed. O((N + M) log N).")

def s_bip(s):
    t = T(s); n, m = int(t[0]), int(t[1]); g = [[] for _ in range(n + 1)]
    for i in range(m):
        a, b = int(t[2 + 2 * i]), int(t[3 + 2 * i]); g[a].append(b); g[b].append(a)
    col = [-1] * (n + 1)
    for s0 in range(1, n + 1):
        if col[s0] != -1: continue
        col[s0] = 0; q = deque([s0])
        while q:
            v = q.popleft()
            for w in g[v]:
                if col[w] == -1: col[w] = col[v] ^ 1; q.append(w)
                elif col[w] == col[v]: return "NO"
    return "YES"
def b_bip(s):
    t = T(s); n, m = int(t[0]), int(t[1]); e = [(int(t[2 + 2 * i]), int(t[3 + 2 * i])) for i in range(m)]
    return "YES" if any(all((mask >> (a - 1) & 1) != (mask >> (b - 1) & 1) for a, b in e) for mask in range(1 << n)) else "NO"
def g_bip(r, big):
    n = 50000 if big else r.randint(3, 7); m = 100000 if big else r.randint(3, 10)
    side = [r.randint(0, 1) for _ in range(n + 1)]; e = []
    for _ in range(m):
        a = r.randint(1, n); b = r.randint(1, n)
        if a == b: continue
        if (big or r.random() < 0.35) and side[a] == side[b]: continue
        e.append(f"{a} {b}")
    return f"{n} {len(e)}\n" + "\n".join(e)
add("premium", "Two Debate Teams", "Graphs", "Medium",
    "N students must be split into two debate teams. M pairs of students are rivals and must be in DIFFERENT teams. Decide whether such a split is possible.",
    "First line: N and M. Next M lines: a b (a != b).", "Print YES or NO.", "1 <= N <= 10^5, 0 <= M <= 2*10^5",
    ["4 4\n1 2\n2 3\n3 4\n4 1", "3 3\n1 2\n2 3\n3 1"], g_bip, s_bip, b_bip, lambda r: g_bip(r, False),
    ["Model students as nodes and rivalries as edges.", "The split exists exactly when the graph is bipartite (no odd cycle).", "Colour each component with BFS, alternating colours; a conflict means NO. Remember the graph can be disconnected."],
    "BFS 2-colouring over every component; an edge between same colours means NO. O(N + M).")

def s_mst(s):
    t = T(s); n, m = int(t[0]), int(t[1]); e = sorted((int(t[4 + 3 * i]), int(t[2 + 3 * i]), int(t[3 + 3 * i])) for i in range(m))
    par = list(range(n + 1))
    def f(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    cost = used = 0
    for w, a, b in e:
        ra, rb = f(a), f(b)
        if ra != rb: par[ra] = rb; cost += w; used += 1
    return str(cost) if used == n - 1 else "-1"
def b_mst(s):   # Prim O(n^2) — independent algorithm
    t = T(s); n, m = int(t[0]), int(t[1]); INF = float("inf"); w = [[INF] * (n + 1) for _ in range(n + 1)]
    for i in range(m):
        a, b, c = int(t[2 + 3 * i]), int(t[3 + 3 * i]), int(t[4 + 3 * i]); w[a][b] = w[b][a] = min(w[a][b], c)
    inT = [False] * (n + 1); d = [INF] * (n + 1); d[1] = 0; tot = 0
    for _ in range(n):
        v = min((x for x in range(1, n + 1) if not inT[x]), key=lambda x: d[x])
        if d[v] == INF: return "-1"
        inT[v] = True; tot += d[v]
        for x in range(1, n + 1):
            if not inT[x] and w[v][x] < d[x]: d[x] = w[v][x]
    return str(tot)
def g_mst(r, big):
    n = 50000 if big else r.randint(1, 7); m = 100000 if big else r.randint(0, 12); e = []
    if big or r.random() < 0.7:
        for v in range(2, n + 1): e.append(f"{r.randint(1, v - 1)} {v} {r.randint(1, 10**6 if big else 20)}")
    while len(e) < m: e.append(f"{r.randint(1, n)} {r.randint(1, n)} {r.randint(1, 10**6 if big else 20)}")
    r.shuffle(e); return f"{n} {len(e)}\n" + "\n".join(e)
add("premium", "Lay Fibre Optic Cables", "Graphs", "Hard",
    "A college wants to connect N buildings with fibre cables. M possible cables are listed; cable i connects buildings a and b and costs w. Find the minimum total cost to connect all buildings (directly or indirectly). Print -1 if it is impossible.",
    "First line: N and M. Next M lines: a b w.", "Print the minimum cost or -1.", "1 <= N <= 10^5, 0 <= M <= 2*10^5, 1 <= w <= 10^6",
    ["4 5\n1 2 1\n2 3 4\n1 3 3\n3 4 2\n2 4 5", "3 1\n1 2 5"], g_mst, s_mst, b_mst, lambda r: g_mst(r, False),
    ["You need a minimum spanning tree.", "Kruskal: sort cables by cost and take each cable that joins two different groups.", "Track groups with Disjoint Set Union. If fewer than N-1 cables are taken, print -1. The total needs 64-bit."],
    "Kruskal with DSU (or Prim with a heap). Answer up to 10^11 → 64-bit. O(M log M).")

def s_swmax(s):
    t = T(s); n, k = int(t[0]), int(t[1]); a = list(map(int, t[2:2 + n])); dq = deque(); out = []
    for i, x in enumerate(a):
        while dq and a[dq[-1]] <= x: dq.pop()
        dq.append(i)
        if dq[0] <= i - k: dq.popleft()
        if i >= k - 1: out.append(a[dq[0]])
    return " ".join(map(str, out))
def b_swmax(s):
    t = T(s); n, k = int(t[0]), int(t[1]); a = list(map(int, t[2:2 + n]))
    return " ".join(str(max(a[i:i + k])) for i in range(n - k + 1))
add("premium", "Peak Server Load per Window", "Stacks & Queues", "Hard",
    "A server logs its load every second for N seconds. For every window of K consecutive seconds, print the maximum load in that window.\nSample 1: 1 3 -1 -3 5 3 6 7 with K = 3 → 3 3 5 5 6 7.",
    "First line: N and K. Second line: N integers.", "Print N-K+1 maxima separated by spaces.", "1 <= K <= N <= 10^6, |load| <= 10^9",
    ["8 3\n1 3 -1 -3 5 3 6 7", "1 1\n-4"], lambda r, big: (lambda n: f"{n} {r.randint(10**4, 10**5) if big else r.randint(1, n)}\n" + (arr(r, n, -10**9, 10**9) if big else arr(r, n, -9, 9)))(150000 if big else r.randint(1, 10)),
    s_swmax, b_swmax, lambda r: (lambda n: f"{n} {r.randint(1, n)}\n" + arr(r, n, -5, 5))(r.randint(1, 9)),
    ["Scanning each window is O(N·K) — too slow for large K.", "An element smaller than a newer element to its right can never be a window maximum again.", "Keep indices in a deque with decreasing values; drop indices that left the window from the front."],
    "Monotonic deque of indices (values decreasing); the front is the window maximum. Each index is pushed and popped once. O(N).")

def s_smaller(s):
    t = T(s); n = int(t[0]); a = list(map(int, t[1:1 + n])); vals = sorted(set(a)); rk = {v: i + 1 for i, v in enumerate(vals)}; m = len(vals); bit = [0] * (m + 1); out = [0] * n
    for i in range(n - 1, -1, -1):
        r_ = rk[a[i]] - 1; c = 0
        while r_: c += bit[r_]; r_ -= r_ & -r_
        out[i] = c; j = rk[a[i]]
        while j <= m: bit[j] += 1; j += j & -j
    return " ".join(map(str, out))
def b_smaller(s):
    t = T(s); n = int(t[0]); a = list(map(int, t[1:1 + n]))
    return " ".join(str(sum(1 for j in range(i + 1, n) if a[j] < a[i])) for i in range(n))
add("premium", "Juniors with Lower Scores", "Sorting", "Hard",
    "N students are listed in order of joining. For each student, count how many students who joined AFTER her have a strictly lower score.\nSample 1: 5 2 6 1 → 2 1 1 0.",
    "First line: N. Second line: N scores.", "Print N counts separated by spaces.", "1 <= N <= 2*10^5, |score| <= 10^9",
    ["4\n5 2 6 1", "3\n7 7 7"], lambda r, big: (lambda n: f"{n}\n" + (arr(r, n, -10**9, 10**9) if big else arr(r, n, -5, 5)))(100000 if big else r.randint(1, 10)),
    s_smaller, b_smaller, lambda r: (lambda n: f"{n}\n" + arr(r, n, 0, 4))(r.randint(1, 9)),
    ["The double loop is O(N²) — 4*10^10 steps for the largest input.", "Process students from right to left, keeping a structure of scores already seen.", "Compress scores to ranks and use a Fenwick tree (or merge sort counting) to count smaller values in O(log N)."],
    "Coordinate compression + Fenwick tree scanning from the right (or modified merge sort). O(N log N).")

def s_lvp(s):
    w = s.strip(); st = [-1]; best = 0
    for i, c in enumerate(w):
        if c == "(": st.append(i)
        else:
            st.pop()
            if not st: st.append(i)
            else: best = max(best, i - st[-1])
    return str(best)
def b_lvp(s):
    w = s.strip(); best = 0
    for i in range(len(w)):
        bal = 0
        for j in range(i, len(w)):
            bal += 1 if w[j] == "(" else -1
            if bal < 0: break
            if bal == 0: best = max(best, j - i + 1)
    return str(best)
add("premium", "Longest Valid Bracket Stretch", "Stacks & Queues", "Hard",
    "Given a string of '(' and ')', find the length of the longest contiguous substring that is a correctly balanced bracket sequence.\nSample 1: ')()())' → '()()' has length 4.",
    "A single string of brackets.", "Print the length (0 if none).", "1 <= length <= 10^6",
    [")()())", "(("], lambda r, big: "".join(r.choice("()") for _ in range(10**6 if big else r.randint(1, 14))),
    s_lvp, b_lvp, lambda r: "".join(r.choice("()") for _ in range(r.randint(1, 12))),
    ["Checking every substring is O(N²) or worse.", "Use a stack of indices, starting with -1 as a base marker.", "On ')', pop; if the stack becomes empty push the current index as the new base, else the length is i - top."],
    "Index stack with a sentinel base; also solvable with two left-to-right / right-to-left counters. O(N).")

def s_wb(s):
    lines = s.strip().split("\n"); n = int(lines[0]); words = set(lines[1].split()); w = lines[2].strip(); L = len(w); mx = max(map(len, words))
    dp = [0] * (L + 1); dp[0] = 1
    for i in range(1, L + 1):
        for k in range(1, min(mx, i) + 1):
            if dp[i - k] and w[i - k:i] in words: dp[i] = (dp[i] + dp[i - k]) % MOD
    return str(dp[L])
def b_wb(s):
    lines = s.strip().split("\n"); words = set(lines[1].split()); w = lines[2].strip()
    @lru_cache(None)
    def f(i):
        if i == len(w): return 1
        return sum(f(j) for j in range(i + 1, len(w) + 1) if w[i:j] in words)
    return str(f(0) % MOD)
def g_wb(r, big):
    alpha = "ab" if not big else "abc"
    words = sorted({"".join(r.choice(alpha) for _ in range(r.randint(1, 3 if not big else 6))) for _ in range(r.randint(1, 5) if not big else 200)})
    if not big: target = "".join(r.choice(words) if r.random() < 0.8 else r.choice(alpha) for _ in range(r.randint(1, 5)))
    else: target = "".join(r.choice(words) for _ in range(12000))[:50000]
    return f"{len(words)}\n{' '.join(words)}\n{target}"
add("premium", "Hashtag Splitter", "Dynamic Programming", "Hard",
    "A hashtag is written without spaces, e.g. 'placementday'. Given a dictionary of N words, count the number of ways to split the hashtag into a sequence of dictionary words (words may be reused), modulo 1000000007.\nSample 1: dictionary {place, placement, ment, day}, hashtag 'placementday' → 'place ment day' and 'placement day' = 2.",
    "First line: N. Second line: N distinct words. Third line: the hashtag.", "Print the number of ways modulo 1000000007.", "1 <= N <= 1000, word length <= 20, hashtag length <= 5*10^4, lowercase letters only",
    ["4\nplace placement ment day\nplacementday", "2\na b\nc"], g_wb, s_wb, b_wb, lambda r: g_wb(r, False),
    ["Let dp[i] = number of ways to split the first i characters.", "dp[i] = sum of dp[i - len] over dictionary words that end exactly at position i.", "Only words up to the maximum word length need checking; store the dictionary in a hash set (or a trie)."],
    "DP over prefixes with a hash set, trying lengths 1..maxLen at each position. O(L · maxLen · maxLen) with substring hashing, or use a trie for O(L · maxLen).")

def s_mcm(s):
    t = T(s); n = int(t[0]); d = list(map(int, t[1:2 + n])); dp = [[0] * n for _ in range(n)]
    for ln in range(2, n + 1):
        for i in range(n - ln + 1):
            j = i + ln - 1; di, dj1 = d[i], d[j + 1]; row = dp[i]
            row[j] = min(row[k] + dp[k + 1][j] + di * d[k + 1] * dj1 for k in range(i, j))
    return str(dp[0][n - 1])
def b_mcm(s):
    t = T(s); n = int(t[0]); d = list(map(int, t[1:2 + n]))
    @lru_cache(None)
    def f(i, j):           # brute over all bracketings via enumeration of split trees
        if i == j: return 0
        return min(f(i, k) + f(k + 1, j) + d[i] * d[k + 1] * d[j + 1] for k in range(i, j))
    return str(f(0, n - 1))
add("premium", "Cheapest Way to Multiply Matrices", "Dynamic Programming", "Hard",
    "N matrices must be multiplied in the given order: matrix i has size d[i-1] x d[i]. Multiplying a p x q matrix by a q x r matrix costs p*q*r operations. Choose where to put brackets to minimise the total cost.\nSample 1: sizes 10x30, 30x5, 5x60 → (AB)C costs 1500 + 3000 = 4500.",
    "First line: N. Second line: N+1 integers d[0..N].", "Print the minimum cost.", "1 <= N <= 200, 1 <= d[i] <= 500",
    ["3\n10 30 5 60", "1\n4 7"], lambda r, big: (lambda n: f"{n}\n" + arr(r, n + 1, 1, 500 if big else 20))(200 if big else r.randint(2, 7)),
    s_mcm, b_mcm, lambda r: (lambda n: f"{n}\n" + arr(r, n + 1, 1, 9))(r.randint(1, 6)),
    ["Some multiplication happens last: it splits the chain into a left part and a right part.", "dp[i][j] = min over k of dp[i][k] + dp[k+1][j] + d[i-1]*d[k]*d[j].", "Fill the table by increasing chain length. Costs fit in 64-bit."],
    "Interval DP over chain lengths. O(N³) = 8*10^6 steps for N = 200.", tl=2)

def s_kpair(s):
    t = T(s); n, k = int(t[0]), int(t[1]); a = sorted(map(int, t[2:2 + n]))
    def cnt(d):
        c = j = 0
        for i in range(n):
            while a[i] - a[j] > d: j += 1
            c += i - j
        return c
    lo, hi = 0, a[-1] - a[0]
    while lo < hi:
        mid = (lo + hi) // 2
        if cnt(mid) >= k: hi = mid
        else: lo = mid + 1
    return str(lo)
def b_kpair(s):
    t = T(s); n, k = int(t[0]), int(t[1]); a = list(map(int, t[2:2 + n]))
    return str(sorted(abs(a[i] - a[j]) for i in range(n) for j in range(i + 1, n))[k - 1])
def g_kpair(r, big):
    n = 100000 if big else r.randint(2, 9); k = r.randint(1, n * (n - 1) // 2)
    return f"{n} {k}\n" + (arr(r, n, 0, 10**9) if big else arr(r, n, 0, 15))
add("premium", "K-th Closest Pair of Houses", "Searching", "Hard",
    "N houses stand on a straight road at positions P[i]. Consider the distance |P[i] - P[j]| for every pair i < j. Print the K-th smallest of these N(N-1)/2 distances.\nSample 1: positions 1 3 1 with K = 1 → distances 2, 0, 2 → the smallest is 0.",
    "First line: N and K. Second line: N positions.", "Print the K-th smallest distance.", "2 <= N <= 10^5, 1 <= K <= N(N-1)/2, 0 <= P[i] <= 10^9",
    ["3 1\n1 3 1", "4 6\n1 6 1 10"], g_kpair, s_kpair, b_kpair, lambda r: g_kpair(r, False),
    ["Listing all pairs is up to 5*10^9 distances — impossible.", "Binary search the answer D: how many pairs have distance <= D?", "After sorting, count pairs <= D with two pointers in O(N). K can exceed 32-bit range."],
    "Sort, then binary search on distance with a two-pointer pair counter. O(N log N + N log(maxP)).")

def s_lip(s):
    t = T(s); r_, c_ = int(t[0]), int(t[1]); a = list(map(int, t[2:2 + r_ * c_])); best = [1] * (r_ * c_)
    for idx in sorted(range(r_ * c_), key=lambda x: a[x], reverse=True):
        i, j = divmod(idx, c_); v = a[idx]; b = 1
        for x, y in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= x < r_ and 0 <= y < c_ and a[x * c_ + y] > v: b = max(b, best[x * c_ + y] + 1)
        best[idx] = b
    return str(max(best))
def b_lip(s):
    t = T(s); r_, c_ = int(t[0]), int(t[1]); a = list(map(int, t[2:2 + r_ * c_]))
    def dfs(i, j):
        res = 1
        for x, y in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= x < r_ and 0 <= y < c_ and a[x * c_ + y] > a[i * c_ + j]: res = max(res, 1 + dfs(x, y))
        return res
    return str(max(dfs(i, j) for i in range(r_) for j in range(c_)))
def g_lip(r, big):
    R, C = (400, 400) if big else (r.randint(1, 4), r.randint(1, 4))
    return f"{R} {C}\n" + "\n".join(arr(r, C, 0, 10**9 if big else 9) for _ in range(R))
add("premium", "Longest Uphill Trek", "Graphs", "Hard",
    "A hill region is an R x C grid of heights. A trekker moves up, down, left or right, and every step must go to a STRICTLY higher cell. Find the number of cells in the longest possible trek.\nSample 1: rows 9 9 4 / 6 6 8 / 2 1 1 → 1 → 2 → 6 → 9 has 4 cells.",
    "First line: R and C. Next R lines: C integers.", "Print the maximum trek length.", "1 <= R, C <= 700, 0 <= height <= 10^9",
    ["3 3\n9 9 4\n6 6 8\n2 1 1", "1 1\n5"], g_lip, s_lip, b_lip, lambda r: g_lip(r, False),
    ["Strictly increasing moves can never form a cycle, so the grid is a DAG.", "Longest path from a cell = 1 + max over higher neighbours.", "Memoise with DFS, or process cells from highest to lowest so neighbours are ready. Deep recursion may overflow the stack for 700 x 700 — prefer the sorted order."],
    "DP on a DAG: sort cells by height descending and relax neighbours (or memoised DFS). O(RC log RC).", tl=3)

# =============================================================== build
TIER_NAME = {"service-basic": "Tier 1 · service companies, standard roles (≈3–4.5 LPA)", "service-advanced": "Tier 2 · specialist / digital roles (≈5–9 LPA)", "premium": "Tier 3 · premium / product roles (10+ LPA)"}
PTS = {"Easy": 10, "Medium": 20, "Hard": 30}
# release plan: 4 per tier now (12), then 2 per tier each Monday (6 a week) for 3 weeks
RELEASE = ["", "", "", "", "2026-12-14", "2026-12-14", "2026-12-21", "2026-12-21", "2026-12-28", "2026-12-28"]
out = []; seen_titles = set(); tier_idx = defaultdict(int)
for k, p in enumerate(P):
    assert p["title"] not in seen_titles; seen_titles.add(p["title"])
    r = random.Random(7000 + k)
    for _ in range(250):
        x = p["small"](r); a, b = p["sol"](x), p["brute"](x)
        assert a.strip() == b.strip(), (p["title"], x, a, b)
    tests = [{"i": s_, "o": p["sol"](s_), "s": 1} for s_ in p["samples"]]
    while len(tests) < 8:
        x = p["gen"](r, False)
        if all(x != t["i"] for t in tests): tests.append({"i": x, "o": p["sol"](x), "s": 0})
    x = p["gen"](r, True); tests.append({"i": x, "o": p["sol"](x), "s": 0})
    rel = RELEASE[tier_idx[p["tier"]]]; tier_idx[p["tier"]] += 1
    out.append({"title": p["title"], "topic": p["topic"], "difficulty": p["diff"], "statement": p["st"], "input_format": p["inf"], "output_format": p["outf"],
                "constraints": p["cons"], "time_limit": p["tl"], "points": PTS[p["diff"]], "practice": 1 if p["tier"] == "service-basic" else 0, "tests": tests,
                "release": rel,
                "meta": {"hints": p["hints"], "approach": p["approach"] + f" [{TIER_NAME[p['tier']]}]", "solutions": {}, "source": {"by": "pack", "tier": p["tier"]}}})
    print(f"{p['title']:<40} {p['diff']:<6} {p['tier']:<17} release={rel or 'now':<10} tests={len(tests)} big={len(x)/1e6:.2f}MB")
json.dump(out, open(sys.argv[1], "w"))
print(len(out), "questions written")
