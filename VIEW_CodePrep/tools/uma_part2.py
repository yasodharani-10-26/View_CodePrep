"""Part 2: 1-D arrays (from 'Uma Overall Coding Dump Question Bank')."""
import bisect, heapq
from collections import Counter, deque
from uma_lib import *

A = "Arrays"
J = lambda v: " ".join(map(str, v)) if v else "-1"
pick = lambda r, a: str(r.choice(a) if r.random() < .7 else r.randint(-5, 25))

Q("Index Positions of an Element", A, "Introduction to arrays", "Easy", "Print all 0-based index positions where X occurs in the array, separated by spaces, or -1 if X is not present.",
  lambda s: (lambda a, x: J([i for i, v in enumerate(a) if v == x[0]]))(*read_arr(s)), g_arrx(1, 15, 0, 9, pick), inf="First line: N. Second line: N integers. Third line: X.", samples=["7\n4 2 7 2 9 2 1\n2"], big=False)
Q("First, Middle and Last Elements", A, "Introduction to arrays", "Easy", "Print the first, middle (index N/2 using integer division, 0-based) and last elements of the array, separated by spaces.",
  lambda s: (lambda a: f"{a[0]} {a[len(a) // 2]} {a[-1]}")(read_arr(s)[0]), g_arr(1, 15, -99, 99), kind="arr", samples=["5\n10 20 30 40 50", "4\n1 2 3 4"], big=False)
Q("Elements at Even and Odd Indices", A, "Introduction to arrays", "Easy", "Print the elements at even indices (0, 2, 4, ...) on the first line and those at odd indices on the second line (print -1 for an empty line).",
  lambda s: (lambda a: J(a[0::2]) + "\n" + J(a[1::2]))(read_arr(s)[0]), g_arr(1, 15, -99, 99), kind="arr", samples=["6\n5 8 1 9 3 7"], big=False)
Q("Reverse an Array", A, "Reversing and rotation", "Easy", "Print the array in reverse order. (Try it both with a second array and in place by swapping.)",
  lambda s: J(read_arr(s)[0][::-1]), g_arr(1, 20, -999, 999, 50000), kind="arr", samples=["5\n1 2 3 4 5"], cons="1 <= N <= 10^5")
Q("Swap Adjacent Pairs", A, "Reversing and rotation", "Easy", "Swap every pair of adjacent elements (1st with 2nd, 3rd with 4th, ...). If N is odd the last element stays. Print the result.",
  lambda s: (lambda a: J([a[i ^ 1] if (i ^ 1) < len(a) else a[i] for i in range(len(a))]))(read_arr(s)[0]), g_arr(1, 15, 0, 99), kind="arr", samples=["5\n1 2 3 4 5"], big=False)

def two(r, nlo=1, nhi=10, vlo=0, vhi=15):
    n, m = r.randint(nlo, nhi), r.randint(nlo, nhi); return f"{n}\n{arr(r, n, vlo, vhi)}\n{m}\n{arr(r, m, vlo, vhi)}"
def rd2(s):
    t = ints(s); n = t[0]; a = t[1:1 + n]; m = t[1 + n]; return a, t[2 + n:2 + n + m]
INF2 = "First line: N. Second line: N integers. Third line: M. Fourth line: M integers."
Q("Are Two Arrays Equal?", A, "Comparison problems", "Easy", "Two arrays are equal if they have the same length and the same element at every position. Print Equal or Not Equal.",
  lambda s: "Equal" if rd2(s)[0] == rd2(s)[1] else "Not Equal", lambda r, b: (lambda a: f"{len(a)}\n{J(a)}\n{len(a)}\n{J(a if r.random() < .5 else a[:-1] + [a[-1] + 1])}")([r.randint(0, 9) for _ in range(r.randint(1, 8))]) if r.random() < .8 else two(r),
  inf=INF2, samples=["3\n1 2 3\n3\n1 2 3"], big=False)
Q("Intersection of Two Arrays", A, "Comparison problems", "Easy", "Print the distinct values that appear in both arrays, in increasing order, or -1 if there are none.",
  lambda s: J(sorted(set(rd2(s)[0]) & set(rd2(s)[1]))), two, inf=INF2, samples=["5\n1 2 2 3 4\n4\n2 4 6 2"], big=False)
Q("Union of Two Arrays", A, "Comparison problems", "Easy", "Print the distinct values that appear in at least one of the arrays, in increasing order.",
  lambda s: J(sorted(set(rd2(s)[0]) | set(rd2(s)[1]))), two, inf=INF2, samples=["4\n1 3 3 5\n3\n2 3 6"], big=False)
Q("Difference of Two Arrays", A, "Comparison problems", "Easy", "Print the elements of the first array that do not appear anywhere in the second array, keeping their order (duplicates kept), or -1.",
  lambda s: J([x for x in rd2(s)[0] if x not in set(rd2(s)[1])]), two, inf=INF2, samples=["6\n1 2 3 4 2 5\n2\n2 4"], big=False)
def g_extra(r, b):
    n = r.randint(1, 10) if not b else 50000; a = [r.randint(-10**6, 10**6) for _ in range(n)]; bb = a[:]; bb.insert(r.randint(0, n), r.randint(-10**6, 10**6)); r.shuffle(bb)
    return f"{n}\n{J(a)}\n{n + 1}\n{J(bb)}"
Q("Find the Extra Element", A, "Comparison problems", "Easy", "The second array contains all elements of the first array (in any order) plus exactly one extra element. Find the extra element.",
  lambda s: str(sum(rd2(s)[1]) - sum(rd2(s)[0])), g_extra, inf=INF2, cons="1 <= N <= 10^5", samples=["4\n3 1 4 1\n5\n1 4 9 3 1"], hints=["Sum difference, or XOR of everything."])
Q("Count Positive, Negative, Zero, Even and Odd", A, "Frequency / counting", "Easy", "Print five lines: the number of positive, negative, zero, even and odd elements, as 'Positive: x' etc.",
  lambda s: (lambda a: f"Positive: {sum(x > 0 for x in a)}\nNegative: {sum(x < 0 for x in a)}\nZero: {sum(x == 0 for x in a)}\nEven: {sum(x % 2 == 0 for x in a)}\nOdd: {sum(x % 2 != 0 for x in a)}")(read_arr(s)[0]),
  g_arr(1, 15, -9, 9), kind="arr", samples=["7\n-3 0 4 7 -8 0 5"], big=False)
def isp(x):
    if x < 2: return False
    i = 2
    while i * i <= x:
        if x % i == 0: return False
        i += 1
    return True
Q("Count Primes in an Array", A, "Frequency / counting", "Easy", "Print how many elements of the array are prime numbers.",
  lambda s: str(sum(isp(x) for x in read_arr(s)[0])), g_arr(1, 20, -10, 200, 20000), kind="arr", cons="1 <= N <= 2*10^4, |A[i]| <= 10^6", samples=["6\n2 4 7 9 11 1"])
Q("Frequency of Each Element", A, "Frequency / counting", "Easy", "For each distinct element, in the order of its first appearance, print a line 'value count'.",
  lambda s: (lambda a: "\n".join(f"{k} {v}" for k, v in Counter(a).items()))(read_arr(s)[0]), g_arr(1, 15, 0, 9, 50000), kind="arr", samples=["7\n4 2 4 5 2 4 1"])
Q("Duplicate Elements", A, "Frequency / counting", "Easy", "Print every value that occurs more than once, each only once, in the order of first appearance, or -1 if there are no duplicates.",
  lambda s: (lambda a: J([k for k, v in Counter(a).items() if v > 1]))(read_arr(s)[0]), g_arr(1, 15, 0, 12, 50000), kind="arr", samples=["8\n4 3 2 7 8 2 3 1"])
Q("Unique Elements", A, "Frequency / counting", "Easy", "Print the elements that occur exactly once, in their original order, or -1 if there are none. (The first of them is the 'first non-repeating element'.)",
  lambda s: (lambda a: J([x for x in a if Counter(a)[x] == 1]))(read_arr(s)[0]), g_arr(1, 15, 0, 12), kind="arr", samples=["7\n9 4 9 6 7 4 5"], big=False)
Q("Single Number (Others Appear Twice)", "Bit Manipulation", "Frequency / counting", "Easy", "Every element appears exactly twice except one. Find that element in O(N) time and O(1) extra space.",
  lambda s: str(__import__('functools').reduce(lambda x, y: x ^ y, read_arr(s)[0])),
  lambda r, b: (lambda v: f"{len(v)}\n{J(v)}")((lambda h: (r.shuffle(h), h)[1])([x for x in r.sample(range(1, 10**9), 50000 if b else r.randint(1, 6)) for _ in (0, 1)][:-1])), kind="arr",
  cons="N is odd, N <= 10^5", samples=["5\n4 1 2 1 2"], hints=["x ^ x = 0 and x ^ 0 = x."])
def mf(a):
    c = Counter(a); hi, lo = max(c.values()), min(c.values())
    return f"{min(k for k in c if c[k] == hi)} {min(k for k in c if c[k] == lo)}"
Q("Most and Least Frequent Element", A, "Frequency / counting", "Easy", "Print the most frequent element and the least frequent element, separated by a space. If several elements tie, print the smallest of them.",
  lambda s: mf(read_arr(s)[0]), g_arr(1, 15, 0, 6, 50000), kind="arr", samples=["8\n3 1 3 2 1 3 4 2"])
def s_ins(s):
    a, x = read_arr(s); p, v = x; a.insert(p - 1, v); return J(a)
Q("Insert an Element at a Position", A, "Array operations (insert / delete / update)", "Easy", "Insert value V at position P (1-based; P = 1 means the beginning, P = N + 1 means the end) and print the new array.",
  s_ins, lambda r, b: (lambda n: f"{n}\n{arr(r, n, 0, 99)}\n{r.randint(1, n + 1)} {r.randint(0, 99)}")(r.randint(1, 10)), inf="First line: N. Second line: N integers. Third line: P and V.", samples=["4\n10 20 30 40\n3 25"], big=False)
def s_del(s):
    a, x = read_arr(s); del a[x[0] - 1]; return J(a)
Q("Delete an Element at a Position", A, "Array operations (insert / delete / update)", "Easy", "Delete the element at position P (1-based) and print the remaining array (print -1 if it becomes empty).",
  s_del, lambda r, b: (lambda n: f"{n}\n{arr(r, n, 0, 99)}\n{r.randint(1, n)}")(r.randint(1, 10)), inf="First line: N. Second line: N integers. Third line: P.", samples=["5\n10 20 30 40 50\n2"], big=False)
Q("Delete All Occurrences of a Value", A, "Array operations (insert / delete / update)", "Easy", "Remove every occurrence of X from the array and print what remains (or -1 if nothing remains).",
  lambda s: (lambda a, x: J([v for v in a if v != x[0]]))(*read_arr(s)), g_arrx(1, 12, 0, 5, lambda r, a: str(r.choice(a))), inf="First line: N. Second line: N integers. Third line: X.", samples=["7\n1 2 3 2 4 2 5\n2"], big=False)
Q("Replace a Value", A, "Array operations (insert / delete / update)", "Easy", "Replace every occurrence of X with Y and print the array.",
  lambda s: (lambda a, x: J([x[1] if v == x[0] else v for v in a]))(*read_arr(s)), g_arrx(1, 12, 0, 5, lambda r, a: f"{r.choice(a)} {r.randint(10, 99)}"), inf="First line: N. Second line: N integers. Third line: X Y.", samples=["5\n1 2 1 3 1\n1 9"], big=False)
def s_occ(s):
    a, x = read_arr(s); x = x[0]; idx = [i for i, v in enumerate(a) if v == x]
    return f"{idx[0] if idx else -1} {idx[-1] if idx else -1} {len(idx)}"
Q("First Occurrence, Last Occurrence and Count", A, "Searching problems", "Easy", "Using linear search on an unsorted array, print the first index (0-based) of X, the last index of X and the number of occurrences. Print -1 -1 0 if X is absent.",
  s_occ, g_arrx(1, 15, 0, 9, pick, 50000), inf="First line: N. Second line: N integers. Third line: X.", samples=["8\n4 7 2 7 1 7 9 3\n7"])
Q("Is the Array Sorted?", A, "Searching problems", "Easy", "Print YES if the array is in non-decreasing order, otherwise NO.",
  lambda s: (lambda a: "YES" if all(a[i] <= a[i + 1] for i in range(len(a) - 1)) else "NO")(read_arr(s)[0]),
  lambda r, b: (lambda a: f"{len(a)}\n{J(a)}")(sorted(r.choices(range(50), k=r.randint(1, 10))) if r.random() < .5 else r.choices(range(50), k=r.randint(1, 10))), kind="arr", samples=["5\n1 3 3 7 9"], big=False)

def g_avgarr(r, b):
    n = r.choice([1, 2, 4, 5, 10, 20, 25]); return f"{n}\n{arr(r, n, -1000, 1000)}"
Q("Sum and Average of an Array", A, "Basic calculations", "Easy", "Print the sum of the elements and their average (sum / N) with exactly two decimal places.",
  lambda s: (lambda a: f"{sum(a)}\n{sum(a) / len(a):.2f}")(read_arr(s)[0]), g_avgarr, kind="arr", samples=["4\n10 20 35 40"], big=False)
Q("Sums of Positive, Negative, Even and Odd Elements", A, "Basic calculations", "Easy", "Print four lines: the sum of positive elements, of negative elements, of even elements and of odd elements, as 'Positive sum: x' etc.",
  lambda s: (lambda a: f"Positive sum: {sum(x for x in a if x > 0)}\nNegative sum: {sum(x for x in a if x < 0)}\nEven sum: {sum(x for x in a if x % 2 == 0)}\nOdd sum: {sum(x for x in a if x % 2)}")(read_arr(s)[0]),
  g_arr(1, 15, -50, 50), kind="arr", samples=["6\n4 -3 7 -8 0 5"], big=False)
Q("Prefix and Suffix Sums", A, "Basic calculations", "Easy", "Print the prefix-sum array (P[i] = A[0] + ... + A[i]) on the first line and the suffix-sum array (S[i] = A[i] + ... + A[N-1]) on the second line.",
  lambda s: (lambda a: J(list(__import__('itertools').accumulate(a))) + "\n" + J(list(__import__('itertools').accumulate(a[::-1]))[::-1]))(read_arr(s)[0]), g_arr(1, 12, -50, 50, 50000), kind="arr", cons="1 <= N <= 10^5, |A[i]| <= 10^9 (use 64-bit)", samples=["4\n1 2 3 4"])
Q("Move Zeros to the End", A, "Rearrangement", "Easy", "Move all zeros to the end of the array while keeping the order of the non-zero elements. Print the array.",
  lambda s: (lambda a: J([x for x in a if x] + [0] * a.count(0)))(read_arr(s)[0]), g_arr(1, 15, 0, 4, 50000), kind="arr", samples=["6\n0 1 0 3 12 0"], hints=["Keep a write pointer for the next non-zero position."])
Q("Negatives to the Left (Stable)", A, "Rearrangement", "Easy", "Move all negative numbers to the left side and the non-negative numbers to the right, keeping the relative order inside each group.",
  lambda s: (lambda a: J([x for x in a if x < 0] + [x for x in a if x >= 0]))(read_arr(s)[0]), g_arr(1, 15, -9, 9, 50000), kind="arr", samples=["6\n3 -1 4 -5 -9 2"])
def s_alt(s):
    a = read_arr(s)[0]; p = [x for x in a if x >= 0]; n = [x for x in a if x < 0]; out = []
    while p or n:
        if p: out.append(p.pop(0))
        if n: out.append(n.pop(0))
    return J(out)
Q("Alternate Positive and Negative", A, "Rearrangement", "Medium", "Rearrange the array so positives (including 0) and negatives alternate, starting with a positive, keeping the original order within each group. When one group runs out, append the rest of the other group.",
  s_alt, g_arr(1, 15, -9, 9), kind="arr", samples=["8\n1 2 3 -4 -1 4 -6 -9"], big=False)
def s_trip(s):
    a, x = read_arr(s); k = x[0]; a.sort(); n = len(a); c = 0
    for i in range(n):
        l, h = i + 1, n - 1
        while l < h:
            t = a[i] + a[l] + a[h]
            if t < k: l += 1
            elif t > k: h -= 1
            else:
                if a[l] == a[h]: c += (h - l + 1) * (h - l) // 2; break
                cl = ch = 1
                while l + cl < h and a[l + cl] == a[l]: cl += 1
                while h - ch > l and a[h - ch] == a[h]: ch += 1
                c += cl * ch; l += cl; h -= ch
    return str(c)
def b_trip(s):
    a, x = read_arr(s); n = len(a)
    return str(sum(1 for i in range(n) for j in range(i + 1, n) for l in range(j + 1, n) if a[i] + a[j] + a[l] == x[0]))
Q("Count Triplets with a Given Sum", A, "Two pointers", "Medium", "Count the triplets of positions i < j < k with A[i] + A[j] + A[k] = X.",
  s_trip, g_arrx(3, 12, -5, 5, lambda r, a: str(r.randint(-6, 6)), 3000), inf="First line: N. Second line: N integers. Third line: X.", cons="3 <= N <= 3000", samples=["6\n1 4 2 3 5 0\n6"],
  brute=b_trip, small=g_arrx(3, 10, -3, 3, lambda r, a: str(r.randint(-4, 4))), hints=["Sort, fix the first element, then use two pointers: O(N^2)."])
def s_subsum(s):
    a, x = read_arr(s); k = x[0]; l = cur = 0
    for h, v in enumerate(a):
        cur += v
        while cur > k and l <= h: cur -= a[l]; l += 1
        if cur == k and l <= h: return f"{l + 1} {h + 1}"
    return "-1"
def b_subsum(s):
    a, x = read_arr(s)
    for h in range(len(a)):
        for l in range(h + 1):
            if sum(a[l:h + 1]) == x[0]: return f"{l + 1} {h + 1}"
    return "-1"
Q("Subarray with Given Sum", A, "Sub-array problems", "Medium", "All elements are positive. Find the subarray with sum exactly S that ENDS first (smallest end position; among those, the shortest). Print its 1-based start and end positions, or -1 if none exists.",
  s_subsum, g_arrx(1, 12, 1, 9, lambda r, a: str(r.randint(1, 30)), 50000), inf="First line: N. Second line: N positive integers. Third line: S.", cons="1 <= N <= 10^5", samples=["6\n1 2 3 7 5 2\n12"],
  brute=b_subsum, small=g_arrx(1, 9, 1, 6, lambda r, a: str(r.randint(1, 20))), hints=["Sliding window: extend the right end, shrink from the left while the sum is too big."])
Q("Sort an Array (Ascending and Descending)", "Sorting", "Sorting algorithms", "Easy", "Print the array sorted in ascending order on the first line and in descending order on the second line. Implement any sorting algorithm yourself (bubble, selection, insertion, merge or quick sort).",
  lambda s: (lambda a: J(sorted(a)) + "\n" + J(sorted(a, reverse=True)))(read_arr(s)[0]), g_arr(1, 15, -99, 99, 50000), kind="arr", cons="1 <= N <= 5*10^4 (O(N^2) sorts may be slow on the largest test)", samples=["5\n5 2 9 1 7"])
def s_sortpos(s):
    a = read_arr(s)[0]; p = iter(sorted(x for x in a if x > 0)); return J([next(p) if x > 0 else x for x in a])
Q("Sort Only the Positive Elements", "Sorting", "Sorting algorithms", "Easy", "Sort the positive elements in ascending order while all other elements (zero and negative) stay at their original positions.",
  s_sortpos, g_arr(1, 15, -9, 9), kind="arr", samples=["7\n5 -1 3 0 2 -7 1"], big=False)
Q("Minimum Difference Between Two Elements", A, "Sub-array problems", "Easy", "Print the minimum absolute difference between any two elements of the array (N >= 2).",
  lambda s: (lambda a: str(min(a[i + 1] - a[i] for i in range(len(a) - 1))))(sorted(read_arr(s)[0])), g_arr(2, 12, -1000, 1000, 50000), kind="arr", cons="2 <= N <= 10^5", samples=["5\n30 5 20 9 1"],
  brute=lambda s: (lambda a: str(min(abs(a[i] - a[j]) for i in range(len(a)) for j in range(i + 1, len(a)))))(read_arr(s)[0]), small=g_arr(2, 9, -20, 20), hints=["After sorting, the closest pair is adjacent."])
def s_maxprod(s):
    a = read_arr(s)[0]; hi = lo = best = a[0]
    for x in a[1:]:
        c = (x, x * hi, x * lo); hi, lo = max(c), min(c); best = max(best, hi)
    return str(best)
Q("Maximum Product Subarray", A, "Sub-array problems", "Medium", "Find the maximum product of a contiguous non-empty subarray.",
  s_maxprod, g_arr(1, 12, -5, 5, 50000), kind="arr", cons="1 <= N <= 5*10^4, |A[i]| <= 2 (the answer fits in 64 bits for the large test)", samples=["4\n2 3 -2 4", "3\n-2 0 -1"],
  brute=lambda s: (lambda a: str(max(__import__('math').prod(a[i:j]) for i in range(len(a)) for j in range(i + 1, len(a) + 1))))(read_arr(s)[0]), small=g_arr(1, 9, -4, 4),
  hints=["Track both the maximum and the minimum product ending at each position (a negative number swaps them)."])
P[-1]["gen"] = lambda r, b: (lambda n: f"{n}\n{arr(r, n, -2, 2) if b else arr(r, n, -5, 5)}")(50 if b else r.randint(1, 12))
def kad(a):
    best = cur = a[0]
    for x in a[1:]: cur = max(x, cur + x); best = max(best, cur)
    return best
def s_circ(s):
    a = read_arr(s)[0]; mx = kad(a)
    if mx < 0: return str(mx)
    return str(max(mx, sum(a) + kad([-x for x in a])))
Q("Maximum Circular Subarray Sum", A, "Sub-array problems", "Medium", "The array is circular (the last element is followed by the first). Find the maximum sum of a non-empty subarray that may wrap around.",
  s_circ, g_arr(1, 12, -10, 10, 50000), kind="arr", cons="1 <= N <= 10^5", samples=["4\n5 -3 5 -1", "3\n-3 -2 -3"],
  brute=lambda s: (lambda a: str(max(sum((a + a)[i:i + L]) for i in range(len(a)) for L in range(1, len(a) + 1))))(read_arr(s)[0]), small=g_arr(1, 8, -6, 6),
  hints=["Answer = max(normal Kadane, total - minimum subarray sum), unless every element is negative."])
def s_nadj(s):
    a = read_arr(s)[0]; inc, exc = 0, 0
    for x in a: inc, exc = exc + x, max(inc, exc)
    return str(max(inc, exc))
Q("Maximum Sum of Non-Adjacent Elements", "Dynamic Programming", "Sub-array problems", "Medium", "Choose elements so that no two chosen elements are next to each other, maximising their sum (choosing nothing gives 0). Elements are non-negative.",
  s_nadj, g_arr(1, 12, 0, 50, 50000), kind="arr", cons="1 <= N <= 10^5", samples=["5\n5 5 10 100 10"],
  brute=lambda s: (lambda a: str(max(sum(a[i] for i in range(len(a)) if m >> i & 1) for m in range(1 << len(a)) if not m & (m >> 1))))(read_arr(s)[0]), small=g_arr(1, 10, 0, 20),
  hints=["dp[i] = max(dp[i-1], dp[i-2] + A[i])."])
def s_lcs(s):
    st = set(read_arr(s)[0]); best = 0
    for x in st:
        if x - 1 not in st:
            y = x
            while y + 1 in st: y += 1
            best = max(best, y - x + 1)
    return str(best)
Q("Longest Consecutive Sequence", A, "Hashing", "Medium", "Find the length of the longest set of consecutive integers (like 4, 5, 6, 7) that all appear in the array, in any order.",
  s_lcs, g_arr(1, 12, 0, 20, 50000), kind="arr", cons="1 <= N <= 10^5 (aim for O(N))", samples=["6\n100 4 200 1 3 2"],
  brute=lambda s: (lambda a: str(max(L for x in a for L in range(1, 30) if all(x + k in a for k in range(L)))))(read_arr(s)[0]), small=g_arr(1, 10, 0, 12),
  hints=["Put all values in a hash set; only start counting from x when x - 1 is absent."])
P[-1]["gen"] = lambda r, b: (lambda n: f"{n}\n{arr(r, n, 0, 10**9) if b else arr(r, n, 0, 20)}")(50000 if b else r.randint(1, 12))
def s_smp(s):
    st = set(read_arr(s)[0]); i = 1
    while i in st: i += 1
    return str(i)
Q("Smallest Missing Positive Integer", A, "Hashing", "Medium", "Find the smallest positive integer that does not occur in the array. The array may contain negatives, zeros and duplicates. Aim for O(N) time and O(1) extra space.",
  s_smp, g_arr(1, 12, -3, 10, 50000), kind="arr", cons="1 <= N <= 10^5", samples=["5\n3 4 -1 1 1", "3\n7 8 9"], hints=["Place each value v in 1..N at index v-1 by swapping (cyclic sort)."])
P[-1]["gen"] = lambda r, b: (lambda n: f"{n}\n{J(r.sample(range(1, n + 3), n) if b else [r.randint(-3, 10) for _ in range(n)])}")(50000 if b else r.randint(1, 12))
def s_pes(s):
    a = read_arr(s)[0]; n = len(a); pre = [1] * (n + 1); suf = [1] * (n + 1)
    for i in range(n): pre[i + 1] = pre[i] * a[i]
    for i in range(n - 1, -1, -1): suf[i] = suf[i + 1] * a[i]
    return J([pre[i] * suf[i + 1] for i in range(n)])
Q("Product of Array Except Self", A, "Prefix techniques", "Medium", "For each index i print the product of all elements except A[i], without using division.",
  s_pes, g_arr(2, 12, -9, 9), kind="arr", cons="2 <= N <= 12, |A[i]| <= 9", samples=["4\n1 2 3 4"], big=False, hints=["result[i] = (product of elements before i) x (product of elements after i)."])
def g_rm(r, b):
    n = 50000 if b else r.randint(2, 12); a = list(range(1, n + 1)); r.shuffle(a); miss = a[0]; a[0] = r.choice(a[1:]); r.shuffle(a); return f"{n}\n{J(a)}"
Q("Repeating and Missing Number", A, "Hashing", "Medium", "The array should contain every number from 1 to N exactly once, but one number is missing and another appears twice. Print the repeating number and the missing number.",
  lambda s: (lambda a: (lambda c: f"{[k for k in c if c[k] == 2][0]} {[x for x in range(1, len(a) + 1) if x not in c][0]}")(Counter(a)))(read_arr(s)[0]), g_rm, kind="arr", cons="2 <= N <= 10^5", samples=["5\n4 3 2 2 1"])
def s_topk(s):
    a, x = read_arr(s); c = Counter(a); return J(sorted(c, key=lambda v: (-c[v], v))[:x[0]])
Q("Top K Frequent Elements", A, "Hashing", "Medium", "Print the K most frequent elements, most frequent first; break ties by smaller value.",
  s_topk, g_arrx(1, 15, 0, 6, lambda r, a: str(r.randint(1, len(set(a)))), 50000), inf="First line: N. Second line: N integers. Third line: K (at most the number of distinct values).", samples=["8\n1 1 1 2 2 3 4 4\n2"])
def s_runmed(s):
    a = read_arr(s)[0]; lo, hi, out = [], [], []
    for x in a:
        heapq.heappush(lo, -x); heapq.heappush(hi, -heapq.heappop(lo))
        if len(hi) > len(lo): heapq.heappush(lo, -heapq.heappop(hi))
        m = -lo[0] if len(lo) > len(hi) else (-lo[0] + hi[0]) / 2
        out.append(f"{m:.1f}")
    return " ".join(out)
Q("Median of a Running Data Stream", A, "Heaps", "Hard", "Numbers arrive one at a time. After each number print the median of all numbers so far, with one decimal place (for an even count, the median is the average of the two middle values).",
  s_runmed, g_arr(1, 12, -50, 50, 50000), kind="arr", cons="1 <= N <= 10^5", samples=["5\n5 15 1 3 8"],
  brute=lambda s: " ".join(f"{(lambda b: b[len(b) // 2] if len(b) % 2 else (b[len(b) // 2 - 1] + b[len(b) // 2]) / 2)(sorted(read_arr(s)[0][:i + 1])):.1f}" for i in range(len(read_arr(s)[0]))), small=g_arr(1, 10, -9, 9),
  hints=["Keep a max-heap for the lower half and a min-heap for the upper half, balanced in size."])
def g_mount(r, b):
    n = 50000 if b else r.randint(3, 12); vals = r.sample(range(1, 3 * n + 10), n); vals.sort(); top = vals[-1]; rest = vals[:-1]; r.shuffle(rest)
    p = r.randint(1, n - 2); left = sorted(rest[:p]); right = sorted(rest[p:], reverse=True); return f"{n}\n{J(left + [top] + right)}"
Q("Peak of a Mountain Array", "Searching", "Binary search", "Medium", "The array strictly increases and then strictly decreases. Print the 0-based index of the peak element using binary search.",
  lambda s: (lambda a: str(a.index(max(a))))(read_arr(s)[0]), g_mount, kind="arr", cons="3 <= N <= 10^5", samples=["6\n1 3 8 12 4 2"], hints=["Compare A[mid] with A[mid + 1] to decide which side the peak is on."])
def s_med2(s):
    t = ints(s); n = t[0]; a = t[1:1 + n]; m = t[1 + n]; b = t[2 + n:2 + n + m]; c = sorted(a + b); k = len(c)
    return f"{(c[k // 2] if k % 2 else (c[k // 2 - 1] + c[k // 2]) / 2):.1f}"
def g_med2(r, b):
    n, m = (50000, 50000) if b else (r.randint(0, 8), r.randint(1, 8)); return f"{n}\n{J(sorted(r.choices(range(-10**6, 10**6), k=n))) if n else ''}\n{m}\n{J(sorted(r.choices(range(-10**6, 10**6), k=m)))}"
Q("Median of Two Sorted Arrays", "Searching", "Binary search", "Hard", "Two sorted arrays are given. Print the median of all their elements together with one decimal place. Aim for O(log(N + M)).",
  s_med2, g_med2, inf="First line: N. Second line: N sorted integers (empty if N = 0). Third line: M. Fourth line: M sorted integers.", cons="0 <= N <= 10^5, 1 <= M <= 10^5", samples=["2\n1 3\n1\n2", "2\n1 2\n2\n3 4"],
  hints=["Binary search the partition point in the shorter array."])
def s_cp(s):
    t = ints(s); n = t[0]; pts = sorted((t[1 + 2 * i], t[2 + 2 * i]) for i in range(n))
    best = float("inf"); strip = []  # sweep line by x with a window ordered by y
    import bisect as bs
    ys = []; j = 0
    for x, y in pts:
        d = int(best ** .5) + 1 if best < float("inf") else None
        while d is not None and j < len(pts) and pts[j][0] < x - d:
            ys.remove((pts[j][1], pts[j][0])); j += 1
        lo = bs.bisect_left(ys, (y - d, -10**18)) if d is not None else 0
        hi = bs.bisect_right(ys, (y + d, 10**18)) if d is not None else len(ys)
        for yy, xx in ys[lo:hi]: best = min(best, (x - xx) ** 2 + (y - yy) ** 2)
        bs.insort(ys, (y, x))
    return str(best)
def b_cp(s):
    t = ints(s); n = t[0]; p = [(t[1 + 2 * i], t[2 + 2 * i]) for i in range(n)]
    return str(min((p[i][0] - p[j][0]) ** 2 + (p[i][1] - p[j][1]) ** 2 for i in range(n) for j in range(i + 1, n)))
def g_cp(r, b):
    n = 20000 if b else r.randint(2, 10); R = 10**6 if b else 20
    return f"{n}\n" + "\n".join(f"{r.randint(-R, R)} {r.randint(-R, R)}" for _ in range(n))
Q("Closest Pair of Points", "Searching", "Divide and conquer", "Hard", "Given N points on a plane, print the SQUARED distance between the closest pair (two points may coincide, giving 0).",
  s_cp, g_cp, inf="First line: N. Next N lines: x y.", cons="2 <= N <= 2*10^4, |x|, |y| <= 10^6 (O(N^2) is too slow for the largest test in Python/Java)", samples=["4\n0 0\n3 4\n1 1\n10 10"],
  brute=b_cp, small=g_cp, hints=["Divide and conquer on x, or sweep by x keeping points within distance d sorted by y."], tl=3)
