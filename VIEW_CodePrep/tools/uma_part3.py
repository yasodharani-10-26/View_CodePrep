"""Part 3: matrices, strings, structures (from 'Uma Overall Coding Dump Question Bank')."""
import itertools, string
from collections import Counter, defaultdict, deque
from functools import lru_cache
from uma_lib import *

MX = "Matrix"
J = lambda v: " ".join(map(str, v)) if v else "-1"
gm = lambda lo=1, hi=5, vlo=-9, vhi=9, **k: g_mat(lo, hi, vlo, vhi, **k)
gs = lambda lo=1, hi=5, vlo=-9, vhi=9, **k: g_mat(lo, hi, vlo, vhi, square=True, **k)

Q("Row Sums and Column Sums", MX, "Row and column operations", "Easy", "Print the sum of each row on the first line and the sum of each column on the second line.",
  lambda s: (lambda m: J([sum(r) for r in m]) + "\n" + J([sum(c) for c in zip(*m)]))(read_mat(s)[0]), gm(big=200), kind="mat", samples=["2 3\n1 2 3\n4 5 6"])
Q("Largest and Smallest in Each Row", MX, "Row and column operations", "Easy", "For every row print its largest and smallest element separated by a space.",
  lambda s: "\n".join(f"{max(r)} {min(r)}" for r in read_mat(s)[0]), gm(), kind="mat", samples=["2 3\n4 9 1\n7 2 8"], big=False)
Q("Row and Column with Maximum Sum", MX, "Row and column operations", "Easy", "Print the 1-based index of the row with the maximum sum and of the column with the maximum sum (smallest index on ties).",
  lambda s: (lambda m: (lambda rs, cs: f"{rs.index(max(rs)) + 1} {cs.index(max(cs)) + 1}")([sum(r) for r in m], [sum(c) for c in zip(*m)]))(read_mat(s)[0]), gm(), kind="mat", samples=["3 3\n1 2 3\n9 0 1\n2 2 2"], big=False)
Q("Matrix Sum, Maximum and Minimum", MX, "2-D array basics", "Easy", "Print the sum of all elements, the maximum element and the minimum element of the matrix, each on its own line.",
  lambda s: (lambda v: f"{sum(v)}\n{max(v)}\n{min(v)}")([x for r in read_mat(s)[0] for x in r]), gm(big=200), kind="mat", samples=["2 2\n3 -1\n7 4"])
Q("Upper and Lower Triangle Elements", MX, "Diagonal operations", "Easy", "For a square matrix print the elements above the main diagonal (row by row) on the first line and the elements below it on the second line (-1 if none).",
  lambda s: (lambda m: J([m[i][j] for i in range(len(m)) for j in range(len(m)) if j > i]) + "\n" + J([m[i][j] for i in range(len(m)) for j in range(len(m)) if j < i]))(read_sq(s)), gs(), kind="sq", samples=["3\n1 2 3\n4 5 6\n7 8 9"], big=False)
def s_swapdiag(s):
    m = read_sq(s); n = len(m)
    for i in range(n): m[i][i], m[i][n - 1 - i] = m[i][n - 1 - i], m[i][i]
    return fmt_mat(m)
Q("Interchange the Two Diagonals", MX, "Diagonal operations", "Easy", "In every row of a square matrix, swap the element on the main diagonal with the element on the secondary diagonal. Print the matrix.",
  s_swapdiag, gs(), kind="sq", samples=["3\n1 2 3\n4 5 6\n7 8 9"], big=False)
def s_addsub(s):
    t = s.split(); r, c = int(t[0]), int(t[1]); v = list(map(int, t[2:])); A_ = v[:r * c]; B_ = v[r * c:2 * r * c]
    return fmt_mat([[A_[i * c + j] + B_[i * c + j] for j in range(c)] for i in range(r)]) + "\n" + fmt_mat([[A_[i * c + j] - B_[i * c + j] for j in range(c)] for i in range(r)])
def g_two_mat(r, b):
    R, C = r.randint(1, 4), r.randint(1, 4); return f"{R} {C}\n" + fmt_mat([[r.randint(-9, 9) for _ in range(C)] for _ in range(R)]) + "\n" + fmt_mat([[r.randint(-9, 9) for _ in range(C)] for _ in range(R)])
Q("Matrix Addition and Subtraction", MX, "Matrix operations", "Easy", "Two R x C matrices A and B are given. Print A + B, then A - B.",
  s_addsub, g_two_mat, inf="First line: R C. Next R lines: matrix A. Next R lines: matrix B.", outf="2R lines: A + B followed by A - B.", samples=["2 2\n1 2\n3 4\n5 6\n7 8"], big=False)
Q("Transpose of a Matrix", MX, "Matrix operations", "Easy", "Print the transpose of the R x C matrix (a C x R matrix).",
  lambda s: fmt_mat([list(c) for c in zip(*read_mat(s)[0])]), gm(big=200), kind="mat", samples=["2 3\n1 2 3\n4 5 6"])
def g_sym(r, b):
    n = r.randint(1, 5); m = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n): m[i][j] = m[j][i] = r.randint(0, 9)
    if r.random() < .4: m[r.randrange(n)][r.randrange(n)] += 1
    return f"{n}\n{fmt_mat(m)}"
Q("Symmetric Matrix Check", MX, "Matrix operations", "Easy", "Print YES if the square matrix equals its transpose, otherwise NO.",
  lambda s: (lambda m: "YES" if all(m[i][j] == m[j][i] for i in range(len(m)) for j in range(len(m))) else "NO")(read_sq(s)), g_sym, kind="sq", samples=["3\n1 2 3\n2 4 5\n3 5 6"], big=False)
def s_types(s):
    m = read_sq(s); n = len(m); up = all(m[i][j] == 0 for i in range(n) for j in range(i)); lo = all(m[i][j] == 0 for i in range(n) for j in range(i + 1, n))
    ide = up and lo and all(m[i][i] == 1 for i in range(n))
    return f"Identity: {'YES' if ide else 'NO'}\nDiagonal: {'YES' if up and lo else 'NO'}\nUpper triangular: {'YES' if up else 'NO'}\nLower triangular: {'YES' if lo else 'NO'}"
def g_types(r, b):
    n = r.randint(1, 4); k = r.randint(0, 4); m = [[(1 if i == j else 0) if k == 0 else (r.randint(1, 5) if i == j else 0) if k == 1 else (r.randint(0, 5) if (j >= i if k == 2 else j <= i) else 0) if k in (2, 3) else r.randint(0, 3) for j in range(n)] for i in range(n)]
    return f"{n}\n{fmt_mat(m)}"
Q("Matrix Type Checks", MX, "Matrix operations", "Easy", "For a square matrix print whether it is an identity matrix, a diagonal matrix, an upper triangular matrix and a lower triangular matrix, in the format shown.",
  s_types, g_types, kind="sq", outf="Four lines: Identity / Diagonal / Upper triangular / Lower triangular: YES or NO", samples=["3\n1 0 0\n0 1 0\n0 0 1"], big=False)
def s_pos(s):
    m, x = read_mat(s); x = int(x[0]); p = [f"({i + 1},{j + 1})" for i, r in enumerate(m) for j, v in enumerate(r) if v == x]
    return " ".join(p) if p else "Not found"
Q("Positions of an Element in a Matrix", MX, "Searching and frequency", "Easy", "Print every position (row,column), 1-based and in row-major order, where X occurs in the matrix, or Not found.",
  s_pos, g_mat(1, 5, 0, 5, extra=lambda r, m: str(r.randint(0, 6))), inf="First line: R C. Next R lines: the matrix. Last line: X.", samples=["2 3\n1 5 2\n5 3 5\n5"], big=False)
def s_swaprows(s):
    m, x = read_mat(s); a, b = int(x[0]) - 1, int(x[1]) - 1; m[a], m[b] = m[b], m[a]; return fmt_mat(m)
Q("Swap Two Rows", MX, "Row and column modification", "Easy", "Swap rows A and B (1-based) of the matrix and print it.",
  s_swaprows, g_mat(1, 5, 0, 9, extra=lambda r, m: f"{r.randint(1, len(m))} {r.randint(1, len(m))}"), inf="First line: R C. Next R lines: the matrix. Last line: A B.", samples=["3 2\n1 2\n3 4\n5 6\n1 3"], big=False)
Q("Flip a Matrix Horizontally and Vertically", MX, "Row and column modification", "Easy", "Print the matrix with each row reversed (horizontal flip), then print the original matrix with its rows in reverse order (vertical flip). Separate the two matrices with a line containing ---.",
  lambda s: (lambda m: fmt_mat([r[::-1] for r in m]) + "\n---\n" + fmt_mat(m[::-1]))(read_mat(s)[0]), gm(), kind="mat", samples=["2 3\n1 2 3\n4 5 6"], big=False)
def s_bound(s):
    m = read_mat(s)[0]; R, C = len(m), len(m[0]); cells = [(i, j) for i in range(R) for j in range(C) if i in (0, R - 1) or j in (0, C - 1)]
    return J([m[i][j] for i, j in cells]) + "\n" + str(sum(m[i][j] for i, j in cells))
Q("Boundary Elements and Their Sum", MX, "Matrix traversals", "Easy", "Print the boundary elements of the matrix in row-major order on the first line and their sum on the second line.",
  s_bound, gm(), kind="mat", samples=["3 3\n1 2 3\n4 5 6\n7 8 9"], big=False)
Q("Snake (Zigzag Row) Order", MX, "Matrix traversals", "Easy", "Print the matrix in snake order: the first row left to right, the second row right to left, and so on, all on one line.",
  lambda s: J([x for i, r in enumerate(read_mat(s)[0]) for x in (r if i % 2 == 0 else r[::-1])]), gm(big=200), kind="mat", samples=["3 3\n1 2 3\n4 5 6\n7 8 9"])
Q("Column-wise Wave Order", MX, "Matrix traversals", "Easy", "Print the matrix column by column in wave order: the first column top to bottom, the second column bottom to top, and so on, all on one line.",
  lambda s: J([x for j, c in enumerate(zip(*read_mat(s)[0])) for x in (c if j % 2 == 0 else c[::-1])]), gm(), kind="mat", samples=["3 3\n1 2 3\n4 5 6\n7 8 9"], big=False)
def s_diagtr(s):
    m = read_mat(s)[0]; R, C = len(m), len(m[0]); out = []
    for d in range(R + C - 1):
        out.append(" ".join(str(m[i][d - i]) for i in range(R) if 0 <= d - i < C))
    return "\n".join(out)
Q("Diagonal Traversal", MX, "Matrix traversals", "Medium", "Print the anti-diagonals of the matrix: line d (starting from 0) contains the elements m[i][j] with i + j = d, from the top row downwards.",
  s_diagtr, gm(), kind="mat", samples=["3 3\n1 2 3\n4 5 6\n7 8 9"], big=False)
def s_saddle(s):
    m = read_mat(s)[0]; out = [m[i][j] for i in range(len(m)) for j in range(len(m[0])) if m[i][j] == min(m[i]) and m[i][j] == max(r[j] for r in m)]
    return J(out)
Q("Saddle Point of a Matrix", MX, "Advanced matrix problems", "Medium", "A saddle point is an element that is the minimum in its row and the maximum in its column. Print all saddle-point values in row-major order, or -1 if there are none.",
  s_saddle, g_mat(1, 5, 0, 9), kind="mat", samples=["3 3\n1 2 3\n4 5 6\n7 8 9"], big=False)
Q("Sparse Matrix Check", MX, "Advanced matrix problems", "Easy", "A matrix is sparse if more than half of its elements are zero. Print the number of zeros and then Sparse or Not Sparse.",
  lambda s: (lambda v: f"{v.count(0)}\n{'Sparse' if v.count(0) * 2 > len(v) else 'Not Sparse'}")([x for r in read_mat(s)[0] for x in r]), g_mat(1, 5, 0, 2), kind="mat", samples=["3 3\n0 0 3\n0 4 0\n0 0 0"], big=False)
def magic(m):
    n = len(m); t = sum(m[0]); ss = [sum(r) for r in m] + [sum(c) for c in zip(*m)] + [sum(m[i][i] for i in range(n)), sum(m[i][n - 1 - i] for i in range(n))]
    return "YES" if all(x == t for x in ss) else "NO"
Q("Magic Square Check", MX, "Advanced matrix problems", "Easy", "Print YES if every row, every column and both diagonals of the square matrix have the same sum, otherwise NO.",
  lambda s: magic(read_sq(s)), lambda r, b: r.choice(["3\n2 7 6\n9 5 1\n4 3 8", "3\n8 1 6\n3 5 7\n4 9 2", "4\n16 3 2 13\n5 10 11 8\n9 6 7 12\n4 15 14 1", gs(1, 4, 1, 9)(r, b), "1\n5"]),
  kind="sq", samples=["3\n2 7 6\n9 5 1\n4 3 8"], big=False)
def g_sorted_mat(r, b):
    R, C = (400, 400) if b else (r.randint(1, 5), r.randint(1, 5)); m = [[0] * C for _ in range(R)]
    for i in range(R):
        for j in range(C): m[i][j] = max(m[i - 1][j] if i else 0, m[i][j - 1] if j else 0) + r.randint(0, 3)
    x = m[r.randrange(R)][r.randrange(C)] if r.random() < .6 else r.randint(0, m[-1][-1] + 2)
    return f"{R} {C}\n{fmt_mat(m)}\n{x}"
def s_staircase(s):
    m, x = read_mat(s); x = int(x[0]); i, j = 0, len(m[0]) - 1
    while i < len(m) and j >= 0:
        if m[i][j] == x: return "Found"
        if m[i][j] > x: j -= 1
        else: i += 1
    return "Not found"
Q("Search in a Row- and Column-Sorted Matrix", "Searching", "Searching in matrices", "Medium", "Every row and every column of the matrix is sorted in non-decreasing order. Print Found if X is present, otherwise Not found. Aim for O(R + C).",
  s_staircase, g_sorted_mat, inf="First line: R C. Next R lines: the matrix. Last line: X.", cons="1 <= R, C <= 700", samples=["3 3\n1 4 7\n2 5 8\n3 6 9\n5"], hints=["Start from the top-right corner: move left if the value is too big, down if too small."])
def g_ones(r, b):
    R, C = (400, 400) if b else (r.randint(1, 5), r.randint(1, 6)); return f"{R} {C}\n" + "\n".join(" ".join(["0"] * (C - k) + ["1"] * k) for k in (r.randint(0, C) for _ in range(R)))
Q("Row with Maximum Number of 1s", MX, "Advanced matrix problems", "Medium", "Each row of the 0/1 matrix is sorted (all 0s before 1s). Print the 1-based index of the row with the most 1s (the first such row), or -1 if the matrix has no 1.",
  lambda s: (lambda c: str(c.index(max(c)) + 1) if max(c) else "-1")([sum(r) for r in read_mat(s)[0]]), g_ones, kind="mat", cons="1 <= R, C <= 600", samples=["3 4\n0 1 1 1\n0 0 1 1\n1 1 1 1"],
  hints=["Walk from the top-right corner: move left on 1, down on 0 — O(R + C)."])
def s_2dsum(s):
    t = s.split("\n"); R, C = map(int, t[0].split()); m = [list(map(int, t[1 + i].split())) for i in range(R)]; P2 = [[0] * (C + 1) for _ in range(R + 1)]
    for i in range(R):
        for j in range(C): P2[i + 1][j + 1] = m[i][j] + P2[i][j + 1] + P2[i + 1][j] - P2[i][j]
    q = int(t[1 + R]); out = []
    for k in range(q):
        a, b_, c, d = map(int, t[2 + R + k].split()); out.append(str(P2[c][d] - P2[a - 1][d] - P2[c][b_ - 1] + P2[a - 1][b_ - 1]))
    return "\n".join(out)
def b_2dsum(s):
    t = s.split("\n"); R, C = map(int, t[0].split()); m = [list(map(int, t[1 + i].split())) for i in range(R)]; q = int(t[1 + R])
    return "\n".join(str(sum(m[i][j] for i in range(a - 1, c) for j in range(b_ - 1, d))) for a, b_, c, d in (map(int, t[2 + R + k].split()) for k in range(q)))
def g_2dsum(r, b):
    R, C = (200, 200) if b else (r.randint(1, 4), r.randint(1, 4)); q = 20000 if b else r.randint(1, 5); qs = []
    for _ in range(q):
        a, c = sorted((r.randint(1, R), r.randint(1, R))); b_, d = sorted((r.randint(1, C), r.randint(1, C))); qs.append(f"{a} {b_} {c} {d}")
    return f"{R} {C}\n" + fmt_mat([[r.randint(-9, 9) for _ in range(C)] for _ in range(R)]) + f"\n{q}\n" + "\n".join(qs)
Q("Sub-matrix Sum Queries (2-D Prefix Sums)", MX, "Advanced matrix problems", "Hard", "Answer Q queries; each gives r1 c1 r2 c2 (1-based) and asks for the sum of the sub-matrix with those corners.",
  s_2dsum, g_2dsum, inf="First line: R C. Next R lines: the matrix. Then Q, then Q lines r1 c1 r2 c2.", cons="1 <= R, C <= 300, 1 <= Q <= 5*10^4", samples=["2 3\n1 2 3\n4 5 6\n2\n1 1 2 2\n1 2 2 3"],
  brute=b_2dsum, small=g_2dsum, hints=["Build P[i][j] = sum of the top-left i x j block; each query is then 4 lookups."])
def s_sq1(s):
    m = read_mat(s)[0]; R, C = len(m), len(m[0]); dp = [[0] * (C + 1) for _ in range(R + 1)]; best = 0
    for i in range(R):
        for j in range(C):
            if m[i][j]: dp[i + 1][j + 1] = 1 + min(dp[i][j], dp[i][j + 1], dp[i + 1][j]); best = max(best, dp[i + 1][j + 1])
    return str(best)
def b_sq1(s):
    m = read_mat(s)[0]; R, C = len(m), len(m[0])
    return str(max([k for k in range(1, min(R, C) + 1) for i in range(R - k + 1) for j in range(C - k + 1) if all(m[a][b_] for a in range(i, i + k) for b_ in range(j, j + k))] or [0]))
Q("Largest Square of 1s", MX, "Advanced matrix problems", "Hard", "Find the side length of the largest square sub-matrix that contains only 1s.",
  s_sq1, lambda r, b: (lambda R, C: f"{R} {C}\n" + fmt_mat([[1 if r.random() < .8 else 0 for _ in range(C)] for _ in range(R)]))(*((350, 350) if b else (r.randint(1, 6), r.randint(1, 6)))),
  kind="mat", cons="1 <= R, C <= 500", samples=["4 5\n1 0 1 0 0\n1 0 1 1 1\n1 1 1 1 1\n1 0 0 1 0"], brute=b_sq1, small=lambda r, b: (lambda R, C: f"{R} {C}\n" + fmt_mat([[1 if r.random() < .75 else 0 for _ in range(C)] for _ in range(R)]))(r.randint(1, 5), r.randint(1, 5)),
  hints=["dp[i][j] = 1 + min(top, left, top-left) when the cell is 1."])
def s_flood(s):
    t = s.split("\n"); R, C = map(int, t[0].split()); m = [list(map(int, t[1 + i].split())) for i in range(R)]; sr, sc, nc = map(int, t[1 + R].split())
    old = m[sr][sc]
    if old != nc:
        q = deque([(sr, sc)]); m[sr][sc] = nc
        while q:
            i, j = q.popleft()
            for a, b_ in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= a < R and 0 <= b_ < C and m[a][b_] == old: m[a][b_] = nc; q.append((a, b_))
    return fmt_mat(m)
def g_flood(r, b):
    R, C = (400, 400) if b else (r.randint(1, 6), r.randint(1, 6)); m = [[r.choice([1, 1, 1, 2]) if b else r.randint(0, 2) for _ in range(C)] for _ in range(R)]
    return f"{R} {C}\n{fmt_mat(m)}\n{r.randrange(R)} {r.randrange(C)} {r.randint(0, 3)}"
Q("Flood Fill", "Graphs", "Advanced matrix problems", "Medium", "Starting from cell (sr, sc) (0-based), change the colour of that cell and of every cell connected to it up/down/left/right with the SAME original colour to the new colour. Print the resulting image.",
  s_flood, g_flood, inf="First line: R C. Next R lines: the image (colours). Last line: sr sc newColour.", cons="1 <= R, C <= 800 (use BFS or an explicit stack — deep recursion may overflow)", samples=["3 3\n1 1 1\n1 1 0\n1 0 1\n1 1 2"])

# ================================================================ strings
S = "Strings"
def s_counts(s):
    t = s.rstrip("\n")
    return "\n".join([f"Length: {len(t)}", f"Alphabets: {sum(c.isalpha() for c in t)}", f"Digits: {sum(c.isdigit() for c in t)}", f"Spaces: {t.count(' ')}",
                      f"Special characters: {sum(not c.isalnum() and c != ' ' for c in t)}", f"Vowels: {sum(c in 'aeiouAEIOU' for c in t)}",
                      f"Consonants: {sum(c.isalpha() and c not in 'aeiouAEIOU' for c in t)}", f"Uppercase: {sum(c.isupper() for c in t)}", f"Lowercase: {sum(c.islower() for c in t)}"])
Q("Character Counts in a String", S, "Character counting", "Easy", "Read a line of text and print its length and the counts of alphabets, digits, spaces, special characters, vowels, consonants, uppercase and lowercase letters, in the format shown. Do not use library length functions.",
  s_counts, lambda r, b: "".join(r.choice(string.ascii_letters + string.digits + "  @#!.,") for _ in range(r.randint(1, 40))), kind="str", outf="Nine lines as in the sample.", samples=["Hello World 2026!"], big=False)
Q("Characters at Even and Odd Indices", S, "Introduction to strings", "Easy", "Print the characters at even indices (0, 2, 4, ...) on the first line and those at odd indices on the second line (print -1 for an empty line).",
  lambda s: (lambda t: (t[0::2] or "-1") + "\n" + (t[1::2] or "-1"))(s.strip()), g_str(1, 15), kind="str", samples=["abcdef"], big=False)
Q("First, Middle and Last Character", S, "Introduction to strings", "Easy", "Print the first, middle (index len/2, integer division) and last characters of the string, separated by spaces.",
  lambda s: (lambda t: f"{t[0]} {t[len(t) // 2]} {t[-1]}")(s.strip()), g_str(1, 15), kind="str", samples=["program"], big=False)
Q("Reverse a String", S, "String modification", "Easy", "Print the string reversed, without using a library reverse function.",
  lambda s: s.rstrip("\n")[::-1], g_str(1, 20, string.ascii_letters + " ", big=50000), kind="str", cons="1 <= |S| <= 10^5", samples=["Vignan"])
Q("Reverse Each Word", S, "String modification", "Easy", "Reverse the characters of every word in the sentence while keeping the words in their original order.",
  lambda s: " ".join(w[::-1] for w in s.split()), g_sentence(1, 8, caps=True), kind="line", samples=["I love Java"], big=False)
Q("Reverse the Order of Words", S, "String modification", "Easy", "Print the words of the sentence in reverse order.",
  lambda s: " ".join(s.split()[::-1]), g_sentence(1, 8, caps=True), kind="line", samples=["placement training starts today"], big=False)
Q("Count Words Starting with a Vowel", S, "Character counting", "Easy", "Count the words whose first letter is a vowel (a, e, i, o, u in either case).",
  lambda s: str(sum(w[0] in "aeiouAEIOU" for w in s.split())), g_sentence(1, 10, caps=True), kind="line", samples=["apple is good"], big=False)
Q("Longest Word in a Sentence", S, "Searching and sorting", "Easy", "Print the longest word of the sentence (the first one if several have the same length).",
  lambda s: max(s.split(), key=len), g_sentence(1, 10), kind="line", samples=["coding builds strong logic"], big=False)
def s_rmch(s):
    L = s.split("\n"); return L[0].replace(L[1][0], "") or "Empty"
Q("Remove All Occurrences of a Character", S, "String modification", "Easy", "Remove every occurrence of the character C from the string S. Print the result, or Empty if nothing remains.",
  s_rmch, lambda r, b: (lambda t: f"{t}\n{r.choice(t)}")(g_str(1, 15, "abcde")(r, b)), inf="First line: S. Second line: C.", samples=["banana\na"], big=False)
def s_repch(s):
    L = s.split("\n"); a, b_ = L[1].split(); return L[0].replace(a, b_)
Q("Replace a Character", S, "String modification", "Easy", "Replace every occurrence of character A in S with character B.",
  s_repch, lambda r, b: (lambda t: f"{t}\n{r.choice(t)} {r.choice('xyz')}")(g_str(1, 15, "abcde")(r, b)), inf="First line: S. Second line: A and B.", samples=["programming\nm n"], big=False)
Q("Remove Duplicate Characters", S, "String modification", "Easy", "Remove repeated characters, keeping only the first occurrence of each character, and print the result.",
  lambda s: "".join(dict.fromkeys(s.strip())), g_str(1, 20, "abcdefg", big=50000), kind="str", samples=["programming"])
def s_cmp(s):
    a, b_ = s.split("\n")[:2]
    return "Equal" if a == b_ else "First string is smaller" if a < b_ else "Second string is smaller"
Q("Compare Two Strings", S, "String validation", "Easy", "Compare two strings lexicographically (character by character by ASCII value) without a library compare function. Print Equal, First string is smaller, or Second string is smaller.",
  s_cmp, lambda r, b: (lambda a: f"{a}\n{a if r.random() < .3 else g_str(1, 6, 'abc')(r, b)}")(g_str(1, 6, "abc")(r, b)), inf="Two lines: the two strings.", samples=["apple\napply"], big=False)
def s_prefsuf(s):
    t, p, q = s.split("\n")[:3]; return f"{'YES' if t.startswith(p) else 'NO'}\n{'YES' if t.endswith(q) else 'NO'}"
Q("Starts With and Ends With", S, "String validation", "Easy", "Print whether S starts with prefix P (first line) and ends with suffix Q (second line), as YES or NO.",
  s_prefsuf, lambda r, b: (lambda t: f"{t}\n{t[:r.randint(1, len(t))] if r.random() < .6 else 'zz'}\n{t[-r.randint(1, len(t)):] if r.random() < .6 else 'q'}")(g_str(1, 12, "abc")(r, b)), inf="Three lines: S, P, Q.", samples=["placement\nplace\nment"], big=False)
def s_kinds(s):
    t = s.strip(); return f"Only alphabets: {'YES' if t.isalpha() else 'NO'}\nOnly digits: {'YES' if t.isdigit() else 'NO'}\nAlphanumeric: {'YES' if t.isalnum() else 'NO'}"
Q("String Content Check", S, "String validation", "Easy", "For a string without spaces, print whether it contains only alphabets, only digits, and only letters/digits (alphanumeric), in the format shown.",
  s_kinds, lambda r, b: r.choice([g_str(1, 8, string.ascii_letters), g_str(1, 8, string.digits), g_str(1, 8, string.ascii_letters + string.digits), g_str(1, 8, string.ascii_letters + "@#_")])(r, b),
  kind="str", outf="Three lines.", samples=["Vignan2026"], big=False)
def s_find(s):
    t, p = s.split("\n")[:2]; return str(t.find(p))
Q("Find a Substring", S, "Searching and sorting", "Easy", "Print the 0-based index of the first occurrence of pattern P in text T, or -1 if P does not occur (naive pattern matching).",
  s_find, lambda r, b: (lambda t: f"{t}\n{t[(i := r.randrange(len(t))):i + r.randint(1, 3)] if r.random() < .6 else g_str(1, 3, 'ab')(r, b)}")(g_str(1, 15, "abc")(r, b)), inf="Two lines: T and P.", samples=["interview\nview"], big=False)
def s_kmp(s):
    t, p = s.split("\n")[:2]; z = p + "\x00" + t; n = len(z); Z = [0] * n; l = r_ = 0
    for i in range(1, n):
        if i < r_: Z[i] = min(r_ - i, Z[i - l])
        while i + Z[i] < n and z[Z[i]] == z[i + Z[i]]: Z[i] += 1
        if i + Z[i] > r_: l, r_ = i, i + Z[i]
    res = [i - len(p) - 1 for i in range(len(p) + 1, n) if Z[i] >= len(p)]
    return f"{len(res)}\n{J(res)}"
def b_kmp(s):
    t, p = s.split("\n")[:2]; res = [i for i in range(len(t) - len(p) + 1) if t[i:i + len(p)] == p]; return f"{len(res)}\n{J(res)}"
def g_kmp(r, b):
    if b: return "a" * 100000 + "\n" + "a" * 1500 + "b"
    t = g_str(1, 20, "ab")(r, b); return f"{t}\n{g_str(1, 3, 'ab')(r, b)}"
Q("All Occurrences of a Pattern (KMP)", S, "Advanced string algorithms", "Hard", "Print the number of (possibly overlapping) occurrences of P in T on the first line and their 0-based starting indices on the second line (-1 if none). Use KMP, Z-algorithm or Rabin-Karp: the naive method is too slow for the largest test.",
  s_kmp, g_kmp, inf="Two lines: T and P.", cons="1 <= |P| <= |T| <= 2*10^5", samples=["abababa\naba"], brute=b_kmp, small=g_kmp, hints=["Build the KMP failure (prefix) function of P."])
def s_chocc(s):
    t, c = s.split("\n")[:2]; idx = [i for i, ch in enumerate(t) if ch == c[0]]
    return f"{idx[0] if idx else -1}\n{idx[-1] if idx else -1}\n{J(idx)}"
Q("Occurrences of a Character", S, "Searching and sorting", "Easy", "Print the first index, the last index and all indices (0-based) of character C in S, each on its own line (-1 when absent).",
  s_chocc, lambda r, b: (lambda t: f"{t}\n{r.choice(t + 'z')}")(g_str(1, 15, "abc")(r, b)), inf="Two lines: S and C.", samples=["banana\na"], big=False)
Q("Sort the Characters of a String", S, "Searching and sorting", "Easy", "Print the characters of S sorted in ascending order on the first line and in descending order on the second line.",
  lambda s: (lambda t: "".join(sorted(t)) + "\n" + "".join(sorted(t, reverse=True)))(s.strip()), g_str(1, 20, big=50000), kind="str", samples=["vignan"])
def s_names(s):
    L = s.strip().split("\n"); n = int(L[0]); w = [x.strip() for x in L[1:1 + n]]; w.sort(); return "\n".join(w) + f"\nSmallest: {w[0]}\nLargest: {w[-1]}"
Q("Sort Names Alphabetically", S, "Searching and sorting", "Easy", "Sort N names in dictionary (ASCII) order and print them, followed by the lexicographically smallest and largest names.",
  s_names, lambda r, b: (lambda n: f"{n}\n" + "\n".join(r.choice(['Ananya', 'Bhavya', 'Charitha', 'Divya', 'anu', 'Zoya', 'Meghana', 'Navya', 'Keerthi', 'Pooja']) for _ in range(n)))(r.randint(1, 8)),
  inf="First line: N. Next N lines: one name each (no spaces).", samples=["4\nNavya\nAnanya\nDivya\nBhavya"], big=False)
def s_dupuniq(s):
    t = s.strip(); c = Counter(t); return (" ".join(k for k in c if c[k] > 1) or "-1") + "\n" + (" ".join(k for k in c if c[k] == 1) or "-1")
Q("Duplicate and Unique Characters", S, "Pattern-based string problems", "Easy", "Print the characters that occur more than once (first line) and those that occur exactly once (second line), each in order of first appearance, separated by spaces (-1 for an empty list).",
  s_dupuniq, g_str(1, 15, "abcdef"), kind="str", samples=["programming"], big=False)
def s_firsts(s):
    t = s.strip(); c = Counter(t); seen = set(); rep = "-1"
    for ch in t:
        if ch in seen: rep = ch; break
        seen.add(ch)
    return next((ch for ch in t if c[ch] == 1), "-1") + "\n" + rep
Q("First Non-Repeating and First Repeating Character", S, "Pattern-based string problems", "Easy", "Print the first character that occurs only once in S, and then the first character whose second occurrence comes earliest while scanning left to right (-1 if none).",
  s_firsts, g_str(1, 15, "abcdef", big=50000), kind="str", samples=["swiss"])
Q("Remove Consecutive Duplicates", S, "Pattern-based string problems", "Easy", "Collapse every run of the same character into a single character (aaabccdd -> abcd).",
  lambda s: "".join(k for k, _ in itertools.groupby(s.strip())), g_str(1, 20, "aab"), kind="str", samples=["aaabccddd"], big=False)
def s_adj(s):
    st = []
    for ch in s.strip():
        if st and st[-1] == ch: st.pop()
        else: st.append(ch)
    return "".join(st) or "Empty"
def b_adj(s):
    t = s.strip(); ch = True
    while ch:
        ch = False
        for i in range(len(t) - 1):
            if t[i] == t[i + 1]: t = t[:i] + t[i + 2:]; ch = True; break
    return t or "Empty"
Q("Remove Adjacent Duplicate Pairs", "Stacks & Queues", "Stack applications", "Medium", "Repeatedly delete two adjacent equal characters until no such pair remains (abbaca -> aaca -> ca). Print the final string, or Empty.",
  s_adj, g_str(1, 20, "ab", big=100000), kind="str", cons="1 <= |S| <= 2*10^5", samples=["abbaca"], brute=b_adj, small=g_str(1, 12, "ab"), hints=["Use a stack: push a character, or pop if it equals the top."])
Q("Rotation of Another String", S, "Pattern-based string problems", "Easy", "Print YES if B can be obtained by rotating A (moving some characters from the front to the back), otherwise NO.",
  lambda s: (lambda a, b_: "YES" if len(a) == len(b_) and b_ in a + a else "NO")(*s.split("\n")[:2]), lambda r, b: (lambda a: f"{a}\n{(lambda k: a[k:] + a[:k])(r.randrange(len(a))) if r.random() < .6 else g_str(len(a), len(a), 'ab')(r, b)}")(g_str(1, 10, "ab")(r, b)),
  inf="Two lines: A and B.", samples=["ABCD\nCDAB"], big=False, hints=["B is a rotation of A exactly when they have equal length and B occurs in A + A."])
Q("All Substrings", S, "Sub-string problems", "Easy", "Print all non-empty substrings of S, one per line, ordered by starting index and then by length.",
  lambda s: (lambda t: "\n".join(t[i:j] for i in range(len(t)) for j in range(i + 1, len(t) + 1)))(s.strip()), g_str(1, 6, "abc"), kind="str", cons="1 <= |S| <= 10", samples=["abc"], big=False)
Q("All Distinct Subsequences", "Recursion & Backtracking", "Sub-string problems", "Medium", "Print every distinct non-empty subsequence of S in lexicographic order, one per line.",
  lambda s: (lambda t: "\n".join(sorted({"".join(t[i] for i in range(len(t)) if m >> i & 1) for m in range(1, 1 << len(t))})))(s.strip()), g_str(1, 8, "abc"), kind="str", cons="1 <= |S| <= 12", samples=["abc"], big=False,
  hints=["Recursion: for each character, either take it or skip it; collect results in a set."])
Q("All Distinct Permutations", "Recursion & Backtracking", "Sub-string problems", "Medium", "Print every distinct permutation of S in lexicographic order, one per line.",
  lambda s: "\n".join(sorted(set("".join(p) for p in itertools.permutations(s.strip())))), g_str(1, 6, "abcd"), kind="str", cons="1 <= |S| <= 7", samples=["aba"], big=False, hints=["Backtracking with a 'used' array; skip a character equal to the previous unused one to avoid duplicates."])
def s_lcp(s):
    L = s.strip().split("\n"); w = L[1:1 + int(L[0])]; p = w[0]
    for x in w[1:]:
        while not x.startswith(p): p = p[:-1]
    return p or "-1"
Q("Longest Common Prefix", S, "Sub-string problems", "Easy", "Print the longest common prefix of N strings, or -1 if there is none.",
  s_lcp, lambda r, b: (lambda pre, n: f"{n}\n" + "\n".join(pre + g_str(0, 4, 'ab')(r, b) for _ in range(n)))(g_str(0, 3, "ab")(r, b), r.randint(1, 5)), inf="First line: N. Next N lines: one string each.", samples=["3\nflower\nflow\nflight"], big=False)
def s_lcsub(s):
    a, b_ = s.split("\n")[:2]; best = 0; prev = [0] * (len(b_) + 1)
    for i in range(1, len(a) + 1):
        cur = [0] * (len(b_) + 1)
        for j in range(1, len(b_) + 1):
            if a[i - 1] == b_[j - 1]: cur[j] = prev[j - 1] + 1; best = max(best, cur[j])
        prev = cur
    return str(best)
Q("Longest Common Substring", S, "Sub-string problems", "Medium", "Print the length of the longest string that appears as a contiguous substring of both A and B.",
  s_lcsub, lambda r, b: f"{g_str(1, 12, 'abc', big=2000)(r, b)}\n{g_str(1, 12, 'abc', big=2000)(r, b)}", inf="Two lines: A and B.", cons="1 <= |A|, |B| <= 2000", samples=["abcdxyz\nxyzabcd"],
  brute=lambda s: (lambda a, b_: str(max([j - i for i in range(len(a)) for j in range(i + 1, len(a) + 1) if a[i:j] in b_] or [0])))(*s.split("\n")[:2]), small=lambda r, b: f"{g_str(1, 8, 'ab')(r, b)}\n{g_str(1, 8, 'ab')(r, b)}",
  hints=["dp[i][j] = dp[i-1][j-1] + 1 when A[i-1] == B[j-1], else 0."])
def s_inter(s):
    a, b_, c = s.split("\n")[:3]
    if len(a) + len(b_) != len(c): return "NO"
    dp = [[False] * (len(b_) + 1) for _ in range(len(a) + 1)]; dp[0][0] = True
    for i in range(len(a) + 1):
        for j in range(len(b_) + 1):
            if i and a[i - 1] == c[i + j - 1] and dp[i - 1][j]: dp[i][j] = True
            if j and b_[j - 1] == c[i + j - 1] and dp[i][j - 1]: dp[i][j] = True
    return "YES" if dp[-1][-1] else "NO"
def b_inter(s):
    a, b_, c = s.split("\n")[:3]
    @lru_cache(None)
    def f(i, j):
        if i + j == len(c): return i == len(a) and j == len(b_)
        return (i < len(a) and a[i] == c[i + j] and f(i + 1, j)) or (j < len(b_) and b_[j] == c[i + j] and f(i, j + 1))
    return "YES" if len(a) + len(b_) == len(c) and f(0, 0) else "NO"
def g_inter(r, b):
    a, b_ = g_str(1, 6 if not b else 1500, "ab")(r, False), g_str(1, 6 if not b else 1500, "ab")(r, False)
    if b: a, b_ = "a" * 1500, "a" * 1499 + "b"
    i = j = 0; c = []
    while i < len(a) or j < len(b_):
        if j >= len(b_) or (i < len(a) and r.random() < .5): c.append(a[i]); i += 1
        else: c.append(b_[j]); j += 1
    c = "".join(c)
    if not b and r.random() < .4: c = c[::-1]
    return f"{a}\n{b_}\n{c}"
Q("Is C an Interleaving (Shuffle) of A and B?", S, "Sub-string problems", "Hard", "C is a valid shuffle of A and B if it contains all characters of A and B, with each string's characters in their original order. Print YES or NO.",
  s_inter, g_inter, inf="Three lines: A, B, C.", cons="1 <= |A|, |B| <= 1500", samples=["ab\ncd\nacbd", "ab\ncd\nbacd"], brute=b_inter, small=g_inter, hints=["dp[i][j]: can the first i characters of A and j of B form the first i + j of C?"])
def s_anaidx(s):
    t, p = s.split("\n")[:2]; k = len(p); need = Counter(p); w = Counter(t[:k]); res = [0] if w == need and len(t) >= k else []
    for i in range(k, len(t)):
        w[t[i]] += 1; w[t[i - k]] -= 1
        if w[t[i - k]] == 0: del w[t[i - k]]
        if w == need: res.append(i - k + 1)
    return J(res)
Q("Anagram Indices of a Pattern", S, "Advanced string algorithms", "Medium", "Print all 0-based starting indices in T where a substring is an anagram (a rearrangement) of P, separated by spaces, or -1.",
  s_anaidx, lambda r, b: f"{g_str(1, 20, 'abc', big=50000)(r, b)}\n{g_str(1, 3, 'abc', big=30)(r, b)}", inf="Two lines: T and P.", cons="1 <= |T| <= 10^5, 1 <= |P| <= |T|", samples=["cbaebabacd\nabc"],
  brute=lambda s: (lambda t, p: J([i for i in range(len(t) - len(p) + 1) if sorted(t[i:i + len(p)]) == sorted(p)]))(*s.split("\n")[:2]), small=lambda r, b: f"{g_str(1, 12, 'ab')(r, b)}\n{g_str(1, 3, 'ab')(r, b)}",
  hints=["Slide a window of length |P| and keep character counts."])
def s_pal1(s):
    t = s.strip(); i, j = 0, len(t) - 1
    ok = lambda a, b_: all(t[a + k] == t[b_ - k] for k in range((b_ - a + 1) // 2))
    while i < j:
        if t[i] != t[j]: return "YES" if ok(i + 1, j) or ok(i, j - 1) else "NO"
        i += 1; j -= 1
    return "YES"
Q("Palindrome After Removing at Most One Character", S, "Advanced string algorithms", "Medium", "Print YES if S is a palindrome or can become one by deleting at most one character, otherwise NO.",
  s_pal1, lambda r, b: (lambda h: h + h[::-1][r.randint(0, 1):] if r.random() < .5 else g_str(1, 10, "ab")(r, b))(g_str(1, 6, "abc", big=50000)(r, b)), kind="str", cons="1 <= |S| <= 10^5", samples=["abca", "abc"],
  brute=lambda s: (lambda t: "YES" if t == t[::-1] or any((t[:i] + t[i + 1:]) == (t[:i] + t[i + 1:])[::-1] for i in range(len(t))) else "NO")(s.strip()), small=g_str(1, 9, "ab"), hints=["Two pointers; at the first mismatch try skipping either the left or the right character."])
def wild(s_, p):
    dp = [[False] * (len(p) + 1) for _ in range(len(s_) + 1)]; dp[0][0] = True
    for j in range(1, len(p) + 1): dp[0][j] = dp[0][j - 1] and p[j - 1] == "*"
    for i in range(1, len(s_) + 1):
        for j in range(1, len(p) + 1):
            dp[i][j] = (dp[i][j - 1] or dp[i - 1][j]) if p[j - 1] == "*" else dp[i - 1][j - 1] and p[j - 1] in (s_[i - 1], "?")
    return dp[-1][-1]
Q("Wildcard Pattern Matching", S, "Advanced string algorithms", "Hard", "Pattern P may contain ? (matches any single character) and * (matches any sequence, including empty). Print YES if P matches the WHOLE string S, otherwise NO.",
  lambda s: "YES" if wild(*s.split("\n")[:2]) else "NO", lambda r, b: f"{g_str(1, 10, 'ab', big=2000)(r, b)}\n{g_str(1, 6, 'ab?*', big=2000)(r, b)}", inf="Two lines: S and P (P may be just *).", cons="1 <= |S|, |P| <= 2000", samples=["adceb\n*a*b", "acdcb\na*c?b"],
  brute=lambda s: (lambda a, p: "YES" if __import__('fnmatch').fnmatchcase(a, p.replace('[', '[[]')) else "NO")(*s.split("\n")[:2]), small=lambda r, b: f"{g_str(1, 7, 'ab')(r, b)}\n{g_str(1, 5, 'ab?*')(r, b)}")
def regex(s_, p):
    @lru_cache(None)
    def f(i, j):
        if j == len(p): return i == len(s_)
        first = i < len(s_) and p[j] in (s_[i], ".")
        if j + 1 < len(p) and p[j + 1] == "*": return f(i, j + 2) or (first and f(i + 1, j))
        return first and f(i + 1, j + 1)
    return f(0, 0)
def g_re(r, b):
    p = "".join(r.choice(["a", "b", ".", "a*", "b*", ".*"]) for _ in range(r.randint(1, 5))); return f"{g_str(1, 8, 'ab')(r, b)}\n{p}"
Q("Regular Expression Matching", S, "Advanced string algorithms", "Hard", "Pattern P may contain . (matches any single character) and x* (zero or more copies of the preceding character x). Print YES if P matches the WHOLE string S, otherwise NO.",
  lambda s: "YES" if regex(*s.split("\n")[:2]) else "NO", g_re, inf="Two lines: S and P (every * follows a letter or a dot).", cons="1 <= |S| <= 20, 1 <= |P| <= 30", samples=["aab\nc*a*b", "mississippi\nmis*is*p*."],
  brute=lambda s: (lambda a, p: "YES" if __import__('re').fullmatch(p, a) else "NO")(*s.split("\n")[:2]), small=g_re, big=False, hints=["dp over (i, j): if P[j+1] is *, either skip 'x*' or consume one matching character."])
def s_minwin(s):
    t, p = s.split("\n")[:2]; need = Counter(p); miss = len(p); l = 0; best = (10**9, 0)
    for r_, ch in enumerate(t):
        if need[ch] > 0: miss -= 1
        need[ch] -= 1
        while miss == 0:
            if r_ - l + 1 < best[0]: best = (r_ - l + 1, l)
            need[t[l]] += 1
            if need[t[l]] > 0: miss += 1
            l += 1
    return t[best[1]:best[1] + best[0]] if best[0] < 10**9 else "-1"
def b_minwin(s):
    t, p = s.split("\n")[:2]; need = Counter(p)
    for L in range(1, len(t) + 1):
        for i in range(len(t) - L + 1):
            if not need - Counter(t[i:i + L]): return t[i:i + L]
    return "-1"
Q("Minimum Window Substring", S, "Advanced string algorithms", "Hard", "Find the shortest substring of S that contains every character of T (with multiplicity). If several have the same length, print the leftmost; print -1 if none exists.",
  s_minwin, lambda r, b: f"{g_str(1, 20, 'abcd', big=50000)(r, b)}\n{g_str(1, 3, 'abcd', big=50)(r, b)}", inf="Two lines: S and T.", cons="1 <= |S| <= 10^5, 1 <= |T| <= 100", samples=["ADOBECODEBANC\nABC"],
  brute=b_minwin, small=lambda r, b: f"{g_str(1, 10, 'abc')(r, b)}\n{g_str(1, 3, 'abc')(r, b)}", hints=["Expand the right end until all characters are covered, then shrink from the left."])
def s_lrs(s):
    t = s.strip(); n = len(t); best = 0; prev = [0] * (n + 1)
    for i in range(1, n + 1):
        cur = [0] * (n + 1)
        for j in range(i + 1, n + 1):
            if t[i - 1] == t[j - 1]: cur[j] = prev[j - 1] + 1; best = max(best, cur[j])
        prev = cur
    return str(best)
Q("Longest Repeating Substring", S, "Advanced string algorithms", "Hard", "Print the length of the longest substring that occurs at least twice in S (the occurrences may overlap), or 0 if none.",
  s_lrs, g_str(1, 15, "ab", big=1500), kind="str", cons="1 <= |S| <= 1500", samples=["banana", "abcd"],
  brute=lambda s: (lambda t: str(max([L for L in range(1, len(t)) for i in range(len(t) - L + 1) if t.find(t[i:i + L], i + 1) != -1] or [0])))(s.strip()), small=g_str(1, 10, "ab"),
  hints=["dp[i][j] = dp[i-1][j-1] + 1 when S[i-1] == S[j-1] and i < j; or binary search on the length with hashing."])
def s_group(s):
    L = s.strip().split("\n"); w = L[1].split(); g = defaultdict(list)
    for x in w: g["".join(sorted(x))].append(x)
    groups = sorted(sorted(v) for v in g.values()); return "\n".join(" ".join(v) for v in groups)
Q("Group Anagrams", S, "Advanced string algorithms", "Medium", "Group the words that are anagrams of each other. Sort the words inside each group, then print the groups (one per line) in lexicographic order of their sorted word lists.",
  s_group, lambda r, b: (lambda n: f"{n}\n" + " ".join(r.choice(['eat', 'tea', 'tan', 'ate', 'nat', 'bat', 'tab', 'abt', 'listen', 'silent', 'enlist', 'cat']) for _ in range(n)))(r.randint(1, 10)),
  inf="First line: N. Second line: N words.", samples=["6\neat tea tan ate nat bat"], big=False, hints=["Use the sorted letters of a word as the key of a hash map."])
def iso(a, b_):
    if len(a) != len(b_): return False
    m1, m2 = {}, {}
    for x, y in zip(a, b_):
        if m1.setdefault(x, y) != y or m2.setdefault(y, x) != x: return False
    return True
Q("Isomorphic Strings", S, "Advanced string algorithms", "Easy", "Two strings are isomorphic if the characters of A can be replaced (consistently, one-to-one) to get B. Print YES or NO.",
  lambda s: "YES" if iso(*s.split("\n")[:2]) else "NO", lambda r, b: (lambda a: f"{a}\n{a.translate(str.maketrans('abc', r.choice(['xyz', 'yxz', 'xxz'])))}")(g_str(1, 10, "abc")(r, b)), inf="Two lines: A and B.", samples=["egg\nadd", "foo\nbar"], big=False)
def s_ver(s):
    a, b_ = [list(map(int, x.split("."))) for x in s.split("\n")[:2]]; n = max(len(a), len(b_)); a += [0] * (n - len(a)); b_ += [0] * (n - len(b_))
    return "1" if a > b_ else "-1" if a < b_ else "0"
Q("Compare Version Numbers", S, "Advanced string algorithms", "Medium", "Compare two version strings such as 1.2.10 and 1.10. Compare the dot-separated numbers from left to right (missing parts count as 0; leading zeros are ignored). Print 1 if the first is greater, -1 if smaller, 0 if equal.",
  s_ver, lambda r, b: "\n".join(".".join(str(r.randint(0, 12)).zfill(r.randint(1, 2)) for _ in range(r.randint(1, 4))) for _ in range(2)), inf="Two lines: the versions.", samples=["1.01\n1.001", "1.0.1\n1"], big=False)
def s_trie(s):
    L = s.strip().split("\n"); n = int(L[0]); w = L[1:1 + n]; q = int(L[1 + n]); cnt = Counter()
    for x in w:
        for k in range(1, len(x) + 1): cnt[x[:k]] += 1
    return "\n".join(str(cnt[L[2 + n + i]]) for i in range(q))
def g_trie(r, b):
    n, q = (20000, 20000) if b else (r.randint(1, 6), r.randint(1, 6)); w = [g_str(1, 6 if not b else 10, "abc")(r, False) for _ in range(n)]
    return f"{n}\n" + "\n".join(w) + f"\n{q}\n" + "\n".join(r.choice(w)[:r.randint(1, 3)] if r.random() < .7 else g_str(1, 3, 'abcd')(r, False) for _ in range(q))
Q("Prefix Search with a Trie", S, "Advanced string algorithms", "Hard", "Insert N words into a dictionary, then answer Q queries: for each prefix print how many inserted words start with it (duplicates count separately).",
  s_trie, g_trie, inf="First line: N. Next N lines: words. Then Q, then Q lines: prefixes.", cons="1 <= N, Q <= 2*10^4, word length <= 10", samples=["4\napple\napp\napt\nbat\n3\nap\napp\nb"],
  brute=lambda s: (lambda L: (lambda n: "\n".join(str(sum(x.startswith(L[2 + n + i]) for x in L[1:1 + n])) for i in range(int(L[1 + n]))))(int(L[0])))(s.strip().split("\n")), small=g_trie,
  hints=["Each trie node stores how many words pass through it."])
def s_postfix(s):
    st = []
    for tok in s.split():
        if tok in "+-*/":
            b_, a = st.pop(), st.pop(); st.append(a + b_ if tok == "+" else a - b_ if tok == "-" else a * b_ if tok == "*" else int(a / b_))
        else: st.append(int(tok))
    return str(st[0])
def g_postfix(r, b):
    def mk(d):
        if d == 0 or r.random() < .3: return [str(r.randint(1, 9))]
        return mk(d - 1) + mk(d - 1) + [r.choice("+-*/")]
    while True:
        e = mk(r.randint(1, 4))
        try: s_postfix(" ".join(e)); return " ".join(e)
        except ZeroDivisionError: pass
Q("Evaluate a Postfix Expression", "Stacks & Queues", "Stack applications", "Medium", "Evaluate a postfix (Reverse Polish) expression with single-digit operands and the operators + - * /. Division truncates toward zero; tokens are separated by spaces.",
  s_postfix, g_postfix, kind="line", samples=["2 3 1 * + 9 -"], big=False, hints=["Push numbers; on an operator pop two values (second operand first) and push the result."])
def s_bigmul(s):
    a, b_ = s.split("\n")[:2]; return str(int(a) * int(b_))
Q("Multiply Two Large Numbers", S, "Advanced string algorithms", "Medium", "Multiply two non-negative integers that may have up to 1000 digits each (too large for any built-in integer type in C/C++/Java). Print the exact product without leading zeros.",
  s_bigmul, lambda r, b: "\n".join(str(r.randint(0, 10**r.randint(1, 1000 if b else 30))) for _ in range(2)), inf="Two lines: the numbers.", cons="Each number has at most 1000 digits", samples=["123456789\n987654321"],
  hints=["School multiplication on digit arrays (O(N*M)) is fast enough; Karatsuba is the divide-and-conquer improvement."])

# ================================================================ structures / records
def s_result(s):
    L = s.strip().split("\n"); n = int(L[0]); rows = []
    for i in range(n):
        p = L[1 + i].split(); nm = p[0]; m = list(map(int, p[1:4])); rows.append((nm, sum(m), "PASS" if min(m) >= 35 else "FAIL"))
    out = [f"{nm} {t} {res}" for nm, t, res in rows]; top = max(rows, key=lambda x: x[1])
    tot = sum(r[1] for r in rows); out.append(f"Topper: {top[0]} {top[1]}"); out.append(f"Class average: {tot // n}.{(tot * 100 // n) % 100:02d}")
    return "\n".join(out)
Q("Student Result Sheet", "Basics & I/O", "Structures and records", "Easy",
  "For N students read the name and marks in three subjects. Print, for each student, the name, total and PASS/FAIL (PASS only if every subject has at least 35). Then print the topper (first one on ties) and the class average of totals truncated to two decimals.",
  s_result, lambda r, b: (lambda n: f"{n}\n" + "\n".join(f"{r.choice(['Ananya', 'Bhavya', 'Divya', 'Harini', 'Navya', 'Pooja'])}{i} {arr(r, 3, 20, 100)}" for i in range(n)))(r.randint(1, 6)),
  inf="First line: N. Next N lines: name and three marks.", outf="N result lines, then Topper and Class average lines.", samples=["3\nAnanya 78 85 90\nBhavya 30 70 65\nDivya 88 92 79"], big=False,
  hints=["Use a struct / class with name and marks fields."])
def s_bonus(s):
    L = s.strip().split("\n"); n = int(L[0]); out = []; best = None
    for i in range(n):
        nm, sal, rt = L[1 + i].split(); sal, rt = int(sal), int(rt); pct = {5: 20, 4: 15, 3: 10}.get(rt, 0); bonus = sal * pct // 100; new = sal + bonus
        out.append(f"{nm} {bonus} {new}")
        if best is None or new > best[1]: best = (nm, new)
    out.append(f"Highest paid: {best[0]} {best[1]}"); return "\n".join(out)
Q("Employee Bonus and Revised Salary", "Basics & I/O", "Structures and records", "Easy",
  "For N employees read the name, monthly salary and performance rating (1-5). Bonus = 20% of salary for rating 5, 15% for 4, 10% for 3, otherwise 0 (integer, rounded down). Print each employee's name, bonus and revised salary, then the highest-paid employee after revision (first one on ties).",
  s_bonus, lambda r, b: (lambda n: f"{n}\n" + "\n".join(f"Emp{i} {r.randint(100, 2000) * 10} {r.randint(1, 5)}" for i in range(n)))(r.randint(1, 6)),
  inf="First line: N. Next N lines: name salary rating.", samples=["3\nRavi 30000 5\nSita 45000 3\nKiran 28000 2"], big=False)
