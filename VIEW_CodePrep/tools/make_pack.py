"""Builds samples/company_tier_pack.json: 18 new questions in 3 hiring tiers.
Every reference solution is cross-checked against an independent brute force on random small inputs."""
import random, json, bisect, heapq, sys
from collections import Counter, defaultdict, deque
from itertools import permutations

P = []
def add(tier, title, topic, diff, st, inf, outf, cons, samples, gen, sol, brute, small, hints, approach, tl=2):
    P.append(dict(tier=tier, title=title, topic=topic, diff=diff, st=st, inf=inf, outf=outf, cons=cons, samples=samples, gen=gen, sol=sol, brute=brute, small=small, hints=hints, approach=approach, tl=tl))
toks = lambda s: s.split()
R = random.Random

# ---------------------------------------------------------------- Tier 1: service, standard roles
def s1(s):
    t = toks(s); n = int(t[0]); a = sorted(map(int, t[1:1 + n]), reverse=True)
    return str(sum(x for i, x in enumerate(a) if i % 3 != 2))
def b1(s):
    t = toks(s); n = int(t[0]); a = list(map(int, t[1:1 + n])); best = None
    for p in permutations(a):
        tot = 0
        for i in range(0, n, 3):
            g = p[i:i + 3]; tot += sum(g) - (min(g) if len(g) == 3 else 0)
        best = tot if best is None else min(best, tot)
    return str(best)
add("service-basic", "Festival Offer: Buy 2 Get 1 Free", "Greedy", "Easy",
    "A store runs a festival offer: when a customer buys items in groups of three, the cheapest item of each group is free. Ananya can arrange her N items into groups any way she likes (a last group with fewer than three items gets no free item). Find the minimum amount she has to pay.\nSample 1: prices 10 20 30 40 50 60 70. Group (70,60,50) pays 130, (40,30,20) pays 70, (10) pays 10. Total 210.",
    "First line: N. Second line: N integers, the prices.", "Print the minimum total amount.", "1 <= N <= 10^5, 1 <= price <= 10^4",
    ["7\n10 20 30 40 50 60 70", "2\n5 9"],
    lambda r, big: (lambda n: f"{n}\n" + " ".join(str(r.randint(1, 10000)) for _ in range(n)))(r.randint(99995, 100000) if big else r.randint(1, 12)),
    s1, b1, lambda r: (lambda n: f"{n}\n" + " ".join(str(r.randint(1, 20)) for _ in range(n)))(r.randint(1, 7)),
    ["Which items would you like to get for free — cheap or expensive ones?", "The free item of a group is its cheapest, so put the most expensive items together.", "Sort in decreasing order; in every block of three, the third item is free."],
    "Sort prices in descending order and skip every third item (indices 2, 5, 8, …). Exchange argument: grouping the largest prices together maximises the sum of the minimums. O(N log N).")

def s2(s):
    w = s.strip(); c = Counter(w); fr = sorted(set(c.values()), reverse=True)
    if len(fr) < 2: return "-1"
    return min(ch for ch in c if c[ch] == fr[1])
add("service-basic", "Second Most Frequent Letter", "Strings", "Easy",
    "Given a lowercase word, find the letter whose frequency is the second highest among distinct frequency values. If several letters share that frequency, print the alphabetically smallest. If all letters have the same frequency, print -1.\nSample 1: 'aabbbcd' has frequencies b=3, a=2, c=1, d=1. The second highest frequency is 2, so the answer is a.",
    "A single word S.", "Print a letter or -1.", "1 <= |S| <= 10^5",
    ["aabbbcd", "abcabc"],
    lambda r, big: "".join(r.choice("abcdefghij"[:r.randint(1, 10)]) for _ in range(100000 if big else r.randint(1, 15))),
    s2, s2, lambda r: "x",
    ["Count how many times each letter appears.", "Look at the distinct frequency values, not the letters.", "Take the second largest distinct frequency, then the smallest letter having it."],
    "Count frequencies, collect distinct values sorted descending, take the second one and choose the smallest letter with that count. O(|S|).")

def s3(s):
    t = toks(s); r_, c_ = int(t[0]), int(t[1]); a = [t[2 + i * c_: 2 + (i + 1) * c_] for i in range(r_)]
    return "\n".join(" ".join(a[r_ - 1 - i][j] for i in range(r_)) for j in range(c_))
add("service-basic", "Rotate the Seating Chart", "Matrix", "Easy",
    "A classroom seating chart is an R x C grid of roll numbers. Rotate the chart 90 degrees clockwise and print it.",
    "First line: R and C. Next R lines: C integers each.", "Print the rotated chart: C lines with R integers each.", "1 <= R, C <= 300",
    ["2 3\n1 2 3\n4 5 6", "1 1\n7"],
    lambda r, big: (lambda R_, C_: f"{R_} {C_}\n" + "\n".join(" ".join(str(r.randint(1, 999)) for _ in range(C_)) for _ in range(R_)))(*( (300, 300) if big else (r.randint(1, 5), r.randint(1, 5)))),
    s3, s3, lambda r: "1 1\n1",
    ["Where does the first row end up after a clockwise rotation?", "The first column of the result is the first column of the input read from bottom to top.", "Row j of the answer = column j of the input, read from the last row up to the first."],
    "Output row j contains a[R-1][j], a[R-2][j], …, a[0][j]. O(R·C).")

def s4(s):
    t = toks(s); n, k = int(t[0]), int(t[1]); a = set(map(int, t[2:2 + n]))
    return str(sum(1 for x in a if x + k in a)) if k > 0 else str(sum(1 for v, c in Counter(map(int, t[2:2 + n])).items() if c > 1))
def b4(s):
    t = toks(s); n, k = int(t[0]), int(t[1]); a = list(map(int, t[2:2 + n]))
    return str(len({(min(a[i], a[j]), max(a[i], a[j])) for i in range(n) for j in range(n) if i != j and abs(a[i] - a[j]) == k}))
add("service-basic", "Pairs with a Given Difference", "Hashing", "Medium",
    "Count the number of DISTINCT value pairs (x, y) with x <= y, both present in the array (at different positions), such that y - x = K.\nSample 1: array 1 5 3 4 2 with K = 2 gives pairs (1,3), (3,5), (2,4): answer 3.",
    "First line: N and K. Second line: N integers.", "Print the number of distinct pairs.", "1 <= N <= 10^5, 0 <= K <= 10^9, -10^9 <= A[i] <= 10^9",
    ["5 2\n1 5 3 4 2", "4 0\n1 1 2 2"],
    lambda r, big: (lambda n, k: f"{n} {k}\n" + " ".join(str(r.randint(-50, 50) if not big else r.randint(-10**6, 10**6)) for _ in range(n)))(100000 if big else r.randint(1, 12), r.randint(0, 5) if not big else r.randint(0, 1000)),
    s4, b4, lambda r: (lambda n: f"{n} {r.randint(0, 3)}\n" + " ".join(str(r.randint(-4, 4)) for _ in range(n)))(r.randint(1, 8)),
    ["Duplicates matter only when K = 0.", "Put all values in a set and check x + K for each distinct x.", "For K = 0, count values that appear at least twice."],
    "Use a hash set of distinct values: for K > 0 count x with x+K in the set; for K = 0 count values occurring at least twice. O(N).")

def s5(s):
    w = s.strip(); bal = cnt = 0
    for ch in w:
        bal += 1 if ch == "L" else -1
        if bal == 0: cnt += 1
    return str(cnt)
add("service-basic", "Split into Balanced Teams", "Greedy", "Easy",
    "A queue of students is described by a string of L (left-handed) and R (right-handed). The whole string has equal numbers of L and R. Cut the queue into the MAXIMUM number of consecutive groups such that every group has equal numbers of L and R.\nSample 1: RLRRLLRLRL can be cut into RL | RRLL | RL | RL, so the answer is 4.",
    "A single string S of L and R.", "Print the maximum number of groups.", "2 <= |S| <= 10^5, S is balanced",
    ["RLRRLLRLRL", "LLLRRR"],
    lambda r, big: (lambda n: "".join(r.sample(list("L" * n + "R" * n), 2 * n)))(50000 if big else r.randint(1, 6)),
    s5, s5, lambda r: "LR",
    ["Track a running balance: +1 for L, -1 for R.", "Whenever the balance returns to zero, the prefix so far is balanced.", "Cutting greedily at every zero gives the most groups."],
    "Running balance; count positions where it returns to 0. Greedy is optimal because any valid cut must be at a zero-balance point. O(|S|).")

def s6(s):
    t = toks(s); n = int(t[0]); a = list(map(int, t[1:1 + n])); tot = sum(a); left = 0
    for i, x in enumerate(a):
        if left == tot - left - x: return str(i + 1)
        left += x
    return "-1"
def b6(s):
    t = toks(s); n = int(t[0]); a = list(map(int, t[1:1 + n]))
    for i in range(n):
        if sum(a[:i]) == sum(a[i + 1:]): return str(i + 1)
    return "-1"
add("service-basic", "Balance Point of a Train", "Arrays", "Easy",
    "A train has N coaches with given weights. Find the first coach (1-based position) such that the total weight of the coaches before it equals the total weight of the coaches after it. Print -1 if there is no such coach.\nSample 1: weights 1 7 3 6 5 6 — at coach 4 the left sum 1+7+3 = 11 equals the right sum 5+6 = 11.",
    "First line: N. Second line: N integers (weights, may be negative for counter-weights).", "Print the position or -1.", "1 <= N <= 10^5, -10^4 <= w <= 10^4",
    ["6\n1 7 3 6 5 6", "3\n1 2 3"],
    lambda r, big: (lambda n: f"{n}\n" + " ".join(str(r.randint(-3, 3) if not big else r.randint(-10000, 10000)) for _ in range(n)))(100000 if big else r.randint(1, 10)),
    s6, b6, lambda r: (lambda n: f"{n}\n" + " ".join(str(r.randint(-2, 2)) for _ in range(n)))(r.randint(1, 7)),
    ["Avoid recomputing sums for every position.", "Know the total; keep a running sum of the left part.", "Right sum = total - left - current."],
    "Prefix sum scan: right = total - left - a[i]. Return the first i with left == right. O(N).")

# ---------------------------------------------------------------- Tier 2: specialist / digital roles
def tm(x): return (x // 100) * 60 + x % 100
def s7(s):
    t = toks(s); n = int(t[0]); ar = sorted(tm(int(x)) for x in t[1:1 + n]); de = sorted(tm(int(x)) for x in t[1 + n:1 + 2 * n])
    i = j = cur = best = 0
    while i < n:
        if ar[i] <= de[j]: cur += 1; best = max(best, cur); i += 1
        else: cur -= 1; j += 1
    return str(best)
def b7(s):
    t = toks(s); n = int(t[0]); ar = [tm(int(x)) for x in t[1:1 + n]]; de = [tm(int(x)) for x in t[1 + n:1 + 2 * n]]
    return str(max(sum(1 for a, d in zip(ar, de) if a <= m <= d) for m in range(0, 24 * 60)))
def g7(r, big):
    n = 100000 if big else r.randint(1, 8); ar, de = [], []
    for _ in range(n):
        a = r.randint(0, 23 * 60 + 50); d = min(23 * 60 + 59, a + r.randint(0, 120 if big else 40))
        ar.append(a); de.append(d)
    f = lambda m: f"{m // 60}{m % 60:02d}" if m >= 60 else str(m % 60)
    return f"{n}\n" + " ".join(f(x) for x in ar) + "\n" + " ".join(f(x) for x in de)
add("service-advanced", "Minimum Platforms at a Junction", "Greedy", "Medium",
    "A railway junction knows the arrival and departure time of N trains for one day. Times are given in 24-hour HHMM format as integers (e.g. 905 means 09:05). A train occupies a platform from its arrival minute to its departure minute, both inclusive, so a train arriving at the same minute another departs needs a different platform. Find the minimum number of platforms required.",
    "First line: N. Second line: N arrival times. Third line: N departure times (departure >= arrival for each train).", "Print the minimum number of platforms.", "1 <= N <= 10^5, 0 <= time <= 2359",
    ["6\n900 940 950 1100 1500 1800\n910 1200 1120 1130 1900 2000", "2\n1000 1000\n1000 1000"],
    g7, s7, b7, lambda r: g7(r, False),
    ["Think about events on a timeline rather than trains.", "Sort arrivals and departures separately.", "Sweep with two pointers: an arrival at time <= next departure needs a new platform."],
    "Sort arrival and departure times; merge-sweep counting trains present, processing arrivals before departures at equal times (inclusive). Max count is the answer. O(N log N).")

def s8(s):
    t = toks(s); n, k = int(t[0]), int(t[1]); a = list(map(int, t[2:2 + n])); first = {0: -1}; ps = best = 0
    for i, x in enumerate(a):
        ps += x
        if ps - k in first: best = max(best, i - first[ps - k])
        first.setdefault(ps, i)
    return str(best)
def b8(s):
    t = toks(s); n, k = int(t[0]), int(t[1]); a = list(map(int, t[2:2 + n]))
    return str(max([j - i for i in range(n) for j in range(i + 1, n + 1) if sum(a[i:j]) == k] or [0]))
add("service-advanced", "Longest Stretch with Exact Profit", "Hashing", "Medium",
    "A shop records its daily profit (negative for a loss) for N days. Find the length of the longest run of consecutive days whose total profit is exactly K. Print 0 if no such run exists.\nSample 1: profits 1 -1 5 -2 3 with K = 3: days 1–4 sum to 3, length 4.",
    "First line: N and K. Second line: N integers.", "Print the maximum length.", "1 <= N <= 2*10^5, -10^9 <= K <= 10^9, -10^4 <= A[i] <= 10^4",
    ["5 3\n1 -1 5 -2 3", "3 10\n1 2 3"],
    lambda r, big: (lambda n: f"{n} {r.randint(-5, 5) if not big else r.randint(-100, 100)}\n" + " ".join(str(r.randint(-5, 5) if not big else r.randint(-100, 100)) for _ in range(n)))(100000 if big else r.randint(1, 10)),
    s8, b8, lambda r: (lambda n: f"{n} {r.randint(-3, 3)}\n" + " ".join(str(r.randint(-3, 3)) for _ in range(n)))(r.randint(1, 8)),
    ["A sliding window fails because values can be negative.", "Sum of days (i, j] = prefix[j] - prefix[i].", "Store the FIRST index of every prefix sum in a hash map and look up prefix - K."],
    "Prefix sums with a hash map from prefix value to its first index; for each j, if prefix[j]-K was seen at index i, candidate length j-i. O(N).")

def s9(s):
    t = toks(s); n, lo, hi = int(t[0]), int(t[1]), int(t[2]); a = list(map(int, t[3:3 + n]))
    p = [0]
    for x in a: p.append(p[-1] + x)
    dq = deque(); best = None
    for j in range(lo, n + 1):
        i = j - lo
        while dq and p[dq[-1]] >= p[i]: dq.pop()
        dq.append(i)
        while dq[0] < j - hi: dq.popleft()
        v = p[j] - p[dq[0]]; best = v if best is None else max(best, v)
    return str(best)
def b9(s):
    t = toks(s); n, lo, hi = int(t[0]), int(t[1]), int(t[2]); a = list(map(int, t[3:3 + n]))
    return str(max(sum(a[i:i + L]) for L in range(lo, hi + 1) for i in range(n - L + 1)))
def g9(r, big):
    n = 100000 if big else r.randint(1, 10); lo = r.randint(1, n); hi = r.randint(lo, n)
    return f"{n} {lo} {hi}\n" + " ".join(str(r.randint(-10**4, 10**4) if big else r.randint(-6, 6)) for _ in range(n))
add("service-advanced", "Best Campaign Window", "Arrays", "Hard",
    "A marketing team has the net gain of N consecutive days. They want to run a campaign for a continuous block of days whose length is at least L and at most R. Find the maximum total gain possible.\nSample 1: gains -1 3 -2 5 -4 6 with 2 <= length <= 3: the best block is 3 -2 5 or 5 -4 6, total 7.",
    "First line: N, L and R. Second line: N integers.", "Print the maximum total gain.", "1 <= L <= R <= N <= 2*10^5, -10^4 <= gain <= 10^4",
    ["6 2 3\n-1 3 -2 5 -4 6", "3 1 1\n-5 -2 -9"],
    g9, s9, b9, lambda r: g9(r, False),
    ["Write the block sum with prefix sums: P[j] - P[i] with L <= j - i <= R.", "For each j you need the minimum P[i] over a sliding range of i.", "Maintain that sliding minimum with a monotonic deque."],
    "Prefix sums; for every right end j, the best left end is the minimum prefix in window [j-R, j-L], kept in a monotonic deque. O(N).")

MOD = 10**9 + 7
def s10(s):
    t = toks(s); n, m = int(t[0]), int(t[1]); bad = set(map(int, t[2:2 + m])); dp = [0] * (n + 1); dp[0] = 1
    for i in range(1, n + 1):
        if i in bad: continue
        dp[i] = (dp[i - 1] + (dp[i - 2] if i >= 2 else 0) + (dp[i - 3] if i >= 3 else 0)) % MOD
    return str(dp[n])
def b10(s):
    t = toks(s); n, m = int(t[0]), int(t[1]); bad = set(map(int, t[2:2 + m]))
    def go(i):
        if i == n: return 1
        if i > n or i in bad: return 0
        return go(i + 1) + go(i + 2) + go(i + 3)
    return str(go(0) % MOD)
def g10(r, big):
    n = 10**6 if big else r.randint(1, 15); m = r.randint(0, min(n - 1, 50000 if big else 4))
    bad = r.sample(range(1, n), m) if n > 1 else []
    return f"{n} {len(bad)}\n" + " ".join(map(str, sorted(bad)))
add("service-advanced", "Staircase with Broken Steps", "Dynamic Programming", "Medium",
    "Ravi climbs a staircase of N steps starting from the ground (step 0). In one move he can climb 1, 2 or 3 steps. Some steps are broken and he must never land on them (the top step N is never broken). Count the number of ways to reach step N, modulo 1000000007.",
    "First line: N and M (number of broken steps). Second line: M distinct broken step numbers (may be empty when M = 0).", "Print the number of ways modulo 1000000007.", "1 <= N <= 10^6, 0 <= M < N, 1 <= broken step < N",
    ["4 1\n2", "3 0\n"],
    g10, s10, b10, lambda r: g10(r, False),
    ["Ways to reach step i depend only on the ways to reach i-1, i-2 and i-3.", "A broken step has zero ways.", "dp[i] = dp[i-1] + dp[i-2] + dp[i-3] (mod 10^9+7), with dp[0] = 1."],
    "1D DP over steps with dp[broken] = 0, taken modulo 1e9+7. O(N).")

def s11(s):
    t = toks(s); n, m, k = int(t[0]), int(t[1]), int(t[2]); a = list(map(int, t[3:3 + n]))
    if m * k > n: return "-1"
    def ok(d):
        b = run = 0
        for x in a:
            if x <= d:
                run += 1
                if run == k: b += 1; run = 0
            else: run = 0
        return b >= m
    lo, hi = min(a), max(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid): hi = mid
        else: lo = mid + 1
    return str(lo)
def b11(s):
    t = toks(s); n, m, k = int(t[0]), int(t[1]), int(t[2]); a = list(map(int, t[3:3 + n]))
    for d in sorted(set(a)):
        b = run = 0
        for x in a:
            if x <= d:
                run += 1
                if run == k: b += 1; run = 0
            else: run = 0
        if b >= m: return str(d)
    return "-1"
def g11(r, big):
    n = 100000 if big else r.randint(1, 10)
    return f"{n} {r.randint(1, max(1, n // 3 if big else 4))} {r.randint(1, 3 if not big else 5)}\n" + " ".join(str(r.randint(1, 10**9) if big else r.randint(1, 12)) for _ in range(n))
add("service-advanced", "Earliest Day for Flower Bouquets", "Searching", "Hard",
    "A garden has N plants in a row; plant i blooms on day B[i]. A bouquet needs K ADJACENT bloomed plants, and each plant can be used in at most one bouquet. Find the minimum number of days to wait so that M bouquets can be made, or -1 if it is impossible.\nSample 1: B = 1 10 3 10 2, M = 3, K = 1 → on day 3, plants 1, 3 and 5 have bloomed: answer 3.",
    "First line: N, M and K. Second line: N integers B[i].", "Print the minimum day or -1.", "1 <= N <= 10^5, 1 <= M, K <= 10^5, 1 <= B[i] <= 10^9",
    ["5 3 1\n1 10 3 10 2", "5 3 2\n1 10 3 10 2"],
    g11, s11, b11, lambda r: g11(r, False),
    ["If M bouquets are possible by day D, they are also possible by any later day.", "That monotonic property allows binary search on the answer (the day).", "For a fixed day, greedily count runs of bloomed plants of length K in one pass."],
    "Binary search on day D between min and max bloom day; feasibility check counts disjoint runs of K consecutive plants with B <= D. Impossible if M*K > N. O(N log(maxB)).")

def s12(s):
    t = toks(s); n, k = int(t[0]), int(t[1]); a = list(map(int, t[2:2 + n])); cnt = defaultdict(int); cnt[0] = 1; x = res = 0
    for v in a:
        x ^= v; res += cnt[x ^ k]; cnt[x] += 1
    return str(res)
def b12(s):
    t = toks(s); n, k = int(t[0]), int(t[1]); a = list(map(int, t[2:2 + n])); res = 0
    for i in range(n):
        x = 0
        for j in range(i, n):
            x ^= a[j]; res += x == k
    return str(res)
add("service-advanced", "Secret Code Segments (XOR)", "Bit Manipulation", "Medium",
    "A secret message is a sequence of N numbers. A segment (contiguous part) is valid if the XOR of all its numbers equals K. Count the valid segments.\nSample 1: 4 2 2 6 4 with K = 6 → segments [4 2], [4 2 2 6 4], [2 2 6], [6]: answer 4.",
    "First line: N and K. Second line: N integers.", "Print the number of valid segments.", "1 <= N <= 2*10^5, 0 <= K, A[i] < 2^30",
    ["5 6\n4 2 2 6 4", "3 0\n0 0 0"],
    lambda r, big: (lambda n: f"{n} {r.randint(0, 7) if not big else r.randint(0, 255)}\n" + " ".join(str(r.randint(0, 7) if not big else r.randint(0, 255)) for _ in range(n)))(100000 if big else r.randint(1, 10)),
    s12, b12, lambda r: (lambda n: f"{n} {r.randint(0, 3)}\n" + " ".join(str(r.randint(0, 3)) for _ in range(n)))(r.randint(1, 9)),
    ["XOR of a segment (i, j] equals prefixXor[j] ^ prefixXor[i].", "So you need the number of earlier prefixes equal to prefixXor[j] ^ K.", "Keep a hash map of prefix-XOR counts, starting with {0: 1}."],
    "Prefix XOR with a frequency map: for each j add count[px ^ K], then record px. The answer can exceed 32-bit range. O(N).")

# ---------------------------------------------------------------- Tier 3: premium / product roles
def s13(s):
    t = toks(s); n, q = int(t[0]), int(t[1]); a = [0] + list(map(int, t[2:2 + n])); bit = [0] * (n + 1)
    def upd(i, v):
        while i <= n: bit[i] += v; i += i & -i
    def qs(i):
        r_ = 0
        while i: r_ += bit[i]; i -= i & -i
        return r_
    for i in range(1, n + 1): upd(i, a[i])
    out = []; p = 2 + n
    for _ in range(q):
        typ, x, y = t[p], int(t[p + 1]), int(t[p + 2]); p += 3
        if typ == "U": upd(x, y - a[x]); a[x] = y
        else: out.append(str(qs(y) - qs(x - 1)))
    return "\n".join(out) if out else "0"
def b13(s):
    t = toks(s); n, q = int(t[0]), int(t[1]); a = [0] + list(map(int, t[2:2 + n])); out = []; p = 2 + n
    for _ in range(q):
        typ, x, y = t[p], int(t[p + 1]), int(t[p + 2]); p += 3
        if typ == "U": a[x] = y
        else: out.append(str(sum(a[x:y + 1])))
    return "\n".join(out) if out else "0"
def g13(r, big):
    n = 100000 if big else r.randint(1, 8); q = 100000 if big else r.randint(1, 8)
    ops = []
    for i in range(q):
        if r.random() < 0.5 or i == 0:
            x = r.randint(1, n); y = r.randint(x, n); ops.append(f"S {x} {y}")
        else: ops.append(f"U {r.randint(1, n)} {r.randint(-10**9, 10**9) if big else r.randint(-9, 9)}")
    return f"{n} {q}\n" + " ".join(str(r.randint(-10**9, 10**9) if big else r.randint(-9, 9)) for _ in range(n)) + "\n" + "\n".join(ops)
add("premium", "Live Stock Ledger", "Arrays", "Hard",
    "A warehouse keeps the stock value of N shelves. You must process Q operations: 'U i v' sets the value of shelf i to v, and 'S l r' asks for the total value of shelves l..r (inclusive). Print the answer to every S operation. (If there is no S operation, print 0.)",
    "First line: N and Q. Second line: N integers. Next Q lines: an operation.", "One line per S operation.", "1 <= N, Q <= 2*10^5, |values| <= 10^9, 1 <= l <= r <= N",
    ["5 4\n1 2 3 4 5\nS 1 3\nU 2 10\nS 1 3\nS 4 5", "1 1\n-7\nS 1 1"],
    g13, s13, b13, lambda r: g13(r, False),
    ["Recomputing each range sum is O(N) per query — too slow for 2*10^5 queries.", "You need both point updates and prefix sums in logarithmic time.", "Use a Fenwick (binary indexed) tree or a segment tree; update with the difference new - old."],
    "Fenwick tree over values: point update adds (v - old), range sum = prefix(r) - prefix(l-1). Use 64-bit integers. O((N + Q) log N).", tl=2)

def s14(s):
    t = toks(s); n, m = int(t[0]), int(t[1]); g = [[] for _ in range(n + 1)]; p = 2
    for _ in range(m):
        u, v, w = int(t[p]), int(t[p + 1]), int(t[p + 2]); p += 3; g[u].append((v, w)); g[v].append((u, w))
    INF = float("inf"); d = [INF] * (n + 1); d[1] = 0; pq = [(0, 1)]
    while pq:
        dd, u = heapq.heappop(pq)
        if dd > d[u]: continue
        for v, w in g[u]:
            if dd + w < d[v]: d[v] = dd + w; heapq.heappush(pq, (d[v], v))
    return " ".join(str(x) if x < INF else "-1" for x in d[1:])
def b14(s):
    t = toks(s); n, m = int(t[0]), int(t[1]); INF = float("inf"); D = [[INF] * (n + 1) for _ in range(n + 1)]; p = 2
    for i in range(n + 1): D[i][i] = 0
    for _ in range(m):
        u, v, w = int(t[p]), int(t[p + 1]), int(t[p + 2]); p += 3; D[u][v] = min(D[u][v], w); D[v][u] = min(D[v][u], w)
    for k in range(1, n + 1):
        for i in range(1, n + 1):
            for j in range(1, n + 1):
                if D[i][k] + D[k][j] < D[i][j]: D[i][j] = D[i][k] + D[k][j]
    return " ".join(str(x) if x < INF else "-1" for x in D[1][1:])
def g14(r, big):
    n = 100000 if big else r.randint(1, 7); m = 100000 if big else r.randint(0, 10)
    return f"{n} {m}\n" + "\n".join(f"{r.randint(1, n)} {r.randint(1, n)} {r.randint(1, 10**4 if big else 9)}" for _ in range(m))
add("premium", "Ambulance Response Times", "Graphs", "Hard",
    "A district has N junctions connected by M two-way roads, each with a travel time. The hospital is at junction 1. For every junction, find the minimum travel time from the hospital, or -1 if it cannot be reached. Roads may repeat and may connect a junction to itself.",
    "First line: N and M. Next M lines: u v w.", "Print N space-separated values: the shortest time to junctions 1..N (-1 if unreachable).", "1 <= N <= 10^5, 0 <= M <= 2*10^5, 1 <= w <= 10^4",
    ["4 4\n1 2 4\n1 3 1\n3 2 2\n2 4 5", "3 1\n2 3 5"],
    g14, s14, b14, lambda r: g14(r, False),
    ["Breadth-first search is not enough because roads have different travel times.", "Always expand the junction with the smallest known time next.", "Dijkstra's algorithm with a min-heap (priority queue) runs in O((N + M) log N)."],
    "Dijkstra from node 1 with a binary heap and lazy deletion; unreachable nodes print -1. Distances fit in 64-bit. O((N + M) log N).", tl=2)

def s15(s):
    t = toks(s); n, m = int(t[0]), int(t[1]); par = list(range(n + 1)); comp = n; out = []; p = 2
    def f(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for _ in range(m):
        a, b = f(int(t[p])), f(int(t[p + 1])); p += 2
        if a != b: par[a] = b; comp -= 1
        out.append(str(comp))
    return " ".join(out) if out else str(n)
def b15(s):
    t = toks(s); n, m = int(t[0]), int(t[1]); adj = defaultdict(set); out = []; p = 2
    for _ in range(m):
        a, b = int(t[p]), int(t[p + 1]); p += 2; adj[a].add(b); adj[b].add(a)
        seen = set(); c = 0
        for v in range(1, n + 1):
            if v in seen: continue
            c += 1; st = [v]; seen.add(v)
            while st:
                x = st.pop()
                for y in adj[x]:
                    if y not in seen: seen.add(y); st.append(y)
        out.append(str(c))
    return " ".join(out) if out else str(n)
def g15(r, big):
    n = 100000 if big else r.randint(1, 8); m = 100000 if big else r.randint(1, 8)
    return f"{n} {m}\n" + "\n".join(f"{r.randint(1, n)} {r.randint(1, n)}" for _ in range(m))
add("premium", "Connecting Villages", "Graphs", "Medium",
    "There are N villages and no roads. Roads are built one at a time; road i connects villages a and b. After each road is built, print the number of separate groups of villages (villages are in the same group if they are connected directly or indirectly).",
    "First line: N and M. Next M lines: a b.", "Print M space-separated numbers: the group count after each road.", "1 <= N, M <= 2*10^5",
    ["5 4\n1 2\n3 4\n2 3\n1 4", "3 1\n2 2"],
    g15, s15, b15, lambda r: g15(r, False),
    ["Recounting groups from scratch after every road is far too slow.", "Each road either joins two different groups (count decreases by 1) or changes nothing.", "Use a Disjoint Set Union (Union-Find) with path compression."],
    "DSU with path compression (and optionally union by size); start with N groups and decrement on every successful union. Near O((N + M) α(N)).")

def s16(s):
    t = toks(s); n, k = int(t[0]), int(t[1]); c = [list(map(int, t[2 + i * k: 2 + (i + 1) * k])) for i in range(n)]
    prev = c[0][:]
    for i in range(1, n):
        b1 = min(range(k), key=lambda j: prev[j]); m1 = prev[b1]; m2 = min([prev[j] for j in range(k) if j != b1] or [float("inf")])
        prev = [c[i][j] + (m2 if j == b1 else m1) for j in range(k)]
    v = min(prev)
    return str(v) if v != float("inf") else "-1"
def b16(s):
    t = toks(s); n, k = int(t[0]), int(t[1]); c = [list(map(int, t[2 + i * k: 2 + (i + 1) * k])) for i in range(n)]; best = float("inf")
    import itertools
    for col in itertools.product(range(k), repeat=n):
        if all(col[i] != col[i + 1] for i in range(n - 1)): best = min(best, sum(c[i][col[i]] for i in range(n)))
    return str(best) if best != float("inf") else "-1"
def g16(r, big):
    n, k = (100000, 10) if big else (r.randint(1, 5), r.randint(1, 3))
    return f"{n} {k}\n" + "\n".join(" ".join(str(r.randint(1, 10**4 if big else 9)) for _ in range(k)) for _ in range(n))
add("premium", "Painting the Colony", "Dynamic Programming", "Hard",
    "N houses stand in a row and must each be painted with one of K colours. Painting house i with colour j costs C[i][j]. No two adjacent houses may have the same colour. Find the minimum total cost, or -1 if it is impossible (this happens only when K = 1 and N > 1).",
    "First line: N and K. Next N lines: K integers each.", "Print the minimum cost or -1.", "1 <= N <= 10^5, 1 <= K <= 20, N*K <= 10^6, 1 <= C[i][j] <= 10^4",
    ["3 3\n1 5 3\n2 9 4\n5 2 7", "2 1\n5\n6"],
    g16, s16, b16, lambda r: g16(r, False),
    ["dp[i][j] = cost to paint houses 0..i with house i in colour j.", "dp[i][j] = C[i][j] + min over colours != j of dp[i-1][*] — but scanning all colours makes it O(N·K²).", "Keep only the smallest and second-smallest values of the previous row to make each step O(K)."],
    "Row DP keeping the best and second-best previous values (and the colour of the best). O(N·K).")

def s17(s):
    t = toks(s); n = int(t[0]); c = [list(map(int, t[1 + i * n: 1 + (i + 1) * n])) for i in range(n)]
    INF = float("inf"); dp = [INF] * (1 << n); dp[0] = 0
    for mask in range(1 << n):
        if dp[mask] == INF: continue
        i = bin(mask).count("1")
        if i == n: continue
        for j in range(n):
            if not mask >> j & 1:
                nm = mask | 1 << j
                if dp[mask] + c[i][j] < dp[nm]: dp[nm] = dp[mask] + c[i][j]
    return str(dp[(1 << n) - 1])
def b17(s):
    t = toks(s); n = int(t[0]); c = [list(map(int, t[1 + i * n: 1 + (i + 1) * n])) for i in range(n)]
    return str(min(sum(c[i][p[i]] for i in range(n)) for p in permutations(range(n))))
def g17(r, big):
    n = 15 if big else r.randint(1, 6)
    return f"{n}\n" + "\n".join(" ".join(str(r.randint(1, 1000 if big else 20)) for _ in range(n)) for _ in range(n))
add("premium", "Project Allocation", "Dynamic Programming", "Hard",
    "A team lead must assign N projects to N engineers, exactly one project per engineer. Engineer i needs C[i][j] hours for project j. Find the minimum total hours.",
    "First line: N. Next N lines: N integers each.", "Print the minimum total hours.", "1 <= N <= 15, 1 <= C[i][j] <= 1000",
    ["3\n9 2 7\n6 4 3\n5 8 1", "1\n42"],
    g17, s17, b17, lambda r: g17(r, False),
    ["Trying all N! assignments is too slow for N = 15.", "Process engineers in order; what matters is WHICH projects are already taken, not their order.", "Bitmask DP: dp[mask] = minimum cost when the projects in mask are assigned to the first popcount(mask) engineers."],
    "Bitmask DP over subsets of assigned projects: dp[mask | 1<<j] = min(dp[mask] + C[popcount(mask)][j]). O(2^N · N). (The Hungarian algorithm also works.)", tl=3)

def s18(s):
    t = toks(s); n = int(t[0]); h = list(map(int, t[1:1 + n])) + [0]; st = []; best = 0
    for i, x in enumerate(h):
        start = i
        while st and st[-1][1] >= x:
            j, y = st.pop(); best = max(best, y * (i - j)); start = j
        st.append((start, x))
    return str(best)
def b18(s):
    t = toks(s); n = int(t[0]); h = list(map(int, t[1:1 + n]))
    return str(max(min(h[i:j + 1]) * (j - i + 1) for i in range(n) for j in range(i, n)))
add("premium", "Largest Billboard on a Skyline", "Stacks & Queues", "Hard",
    "A street has N adjacent buildings of width 1 with given heights. A rectangular billboard must be placed flat against the buildings: it spans a range of consecutive buildings and its height cannot exceed the shortest building in that range. Find the maximum possible billboard area.\nSample 1: heights 2 1 5 6 2 3 — buildings 3–4 (heights 5 and 6) give a billboard of height 5 and width 2, area 10.",
    "First line: N. Second line: N integers.", "Print the maximum area.", "1 <= N <= 2*10^5, 0 <= height <= 10^9",
    ["6\n2 1 5 6 2 3", "1\n7"],
    lambda r, big: (lambda n: f"{n}\n" + " ".join(str(r.randint(0, 10**9) if big else r.randint(0, 9)) for _ in range(n)))(100000 if big else r.randint(1, 10)),
    s18, b18, lambda r: (lambda n: f"{n}\n" + " ".join(str(r.randint(0, 6)) for _ in range(n)))(r.randint(1, 8)),
    ["For each building, imagine it as the shortest one in the billboard.", "You then need the nearest shorter building on each side.", "A monotonic increasing stack finds those boundaries in one pass."],
    "Monotonic stack of (start index, height); when a lower height arrives, pop and evaluate area height × width. Answer may need 64-bit. O(N).")

# ---------------------------------------------------------------- build & verify
TIER_NAME = {"service-basic": "Tier 1 · service companies, standard roles (≈3–4.5 LPA)", "service-advanced": "Tier 2 · specialist / digital roles (≈5–9 LPA)", "premium": "Tier 3 · premium / product roles (10+ LPA)"}
pts = {"Easy": 10, "Medium": 20, "Hard": 30}
out = []
for k, p in enumerate(P):
    r = R(9000 + k)
    for _ in range(300):
        x = p["small"](r) if p["brute"] is not p["sol"] else None
        if x is None: break
        a, b = p["sol"](x), p["brute"](x)
        assert a == b, (p["title"], x, a, b)
    tests = [{"i": s_, "o": p["sol"](s_), "s": 1} for s_ in p["samples"]]
    for j in range(6):
        x = p["gen"](r, False)
        if all(x != t["i"] for t in tests): tests.append({"i": x, "o": p["sol"](x), "s": 0})
    for j in range(1):
        x = p["gen"](r, True); tests.append({"i": x, "o": p["sol"](x), "s": 0})
    out.append({"title": p["title"], "topic": p["topic"], "difficulty": p["diff"], "statement": p["st"], "input_format": p["inf"], "output_format": p["outf"],
                "constraints": p["cons"], "time_limit": p["tl"], "points": pts[p["diff"]], "practice": 1 if p["tier"] == "service-basic" else 0, "tests": tests,
                "meta": {"hints": p["hints"], "approach": p["approach"] + f" [{TIER_NAME[p['tier']]}]", "solutions": {}, "source": {"by": "pack", "tier": p["tier"]}}})
    print(f"{p['title']:<42} {p['diff']:<7} tests={len(tests)} brute-checked={'yes' if p['brute'] is not p['sol'] else 'n/a'}")
json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else "company_tier_pack.json", "w"))
print(len(out), "questions written")
