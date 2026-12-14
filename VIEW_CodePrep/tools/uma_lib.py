"""Small DSL used to turn the trainer's question dump into fully tested CodePrep questions.
Every question = statement + reference solution + input generator; tests are produced by running the
reference solution, and the trickier ones are cross-checked against an independent brute force."""
import random, string

P = []
T = lambda s: s.split()
MOD = 10**9 + 7
TIER = {"Easy": "service-basic", "Medium": "service-advanced", "Hard": "premium"}


def arr(r, n, lo, hi): return " ".join(str(r.randint(lo, hi)) for _ in range(n))


def ints(s): return list(map(int, s.split()))


def read_arr(s):
    t = ints(s); n = t[0]; return t[1:1 + n], t[1 + n:]


def read_mat(s):
    t = s.split(); r, c = int(t[0]), int(t[1]); v = list(map(int, t[2:2 + r * c]))
    return [v[i * c:(i + 1) * c] for i in range(r)], t[2 + r * c:]


def read_sq(s):
    t = s.split(); n = int(t[0]); v = list(map(int, t[1:1 + n * n]))
    return [v[i * n:(i + 1) * n] for i in range(n)]


def fmt_mat(m): return "\n".join(" ".join(map(str, row)) for row in m)


# ---------------------------------------------------------------- input-kind defaults
def g_num(lo, hi, big=None):
    return lambda r, b: str(r.randint(*(big if (b and big) else (lo, hi))))


def g_arr(nlo, nhi, vlo, vhi, big_n=None):
    def g(r, b):
        n = big_n if (b and big_n) else r.randint(nlo, nhi)
        return f"{n}\n{arr(r, n, vlo, vhi)}"
    return g


def g_arrx(nlo, nhi, vlo, vhi, xf, big_n=None):
    """array + one extra line produced by xf(r, a)"""
    def g(r, b):
        n = big_n if (b and big_n) else r.randint(nlo, nhi); a = [r.randint(vlo, vhi) for _ in range(n)]
        return f"{n}\n{' '.join(map(str, a))}\n{xf(r, a)}"
    return g


def g_mat(rlo, rhi, vlo, vhi, square=False, extra=None, big=None):
    def g(r, b):
        if b and big: R = C = big
        else:
            R = r.randint(rlo, rhi); C = R if square else r.randint(rlo, rhi)
        m = [[r.randint(vlo, vhi) for _ in range(C)] for _ in range(R)]
        head = f"{R}" if square else f"{R} {C}"
        s = head + "\n" + fmt_mat(m)
        return s + ("\n" + extra(r, m) if extra else "")
    return g


def g_str(lo, hi, alpha=string.ascii_lowercase, big=None):
    return lambda r, b: "".join(r.choice(alpha) for _ in range(big if (b and big) else r.randint(lo, hi)))


WORDS = ("apple orange is good java code ice under every one test vignan placement interview array string matrix "
         "data team umbrella eagle owl input output logic level radar noon bank queue stack tree").split()


def g_sentence(lo, hi, caps=False):
    def g(r, b):
        w = [r.choice(WORDS) for _ in range(r.randint(lo, hi))]
        if caps: w = [x.capitalize() if r.random() < 0.4 else x for x in w]
        return " ".join(w)
    return g


KIND = {
    "num": ("A single integer N.", None),
    "arr": ("First line: N. Second line: N integers.", None),
    "mat": ("First line: R and C. Next R lines: C integers each.", None),
    "sq": ("First line: N. Next N lines: N integers each (a square matrix).", None),
    "str": ("A single line containing the string S.", None),
    "line": ("A single line containing a sentence (words separated by single spaces).", None),
    "none": ("No input.", None),
}


def Q(title, topic, sub, diff, st, sol, gen, inf=None, outf="", cons="", samples=None, brute=None, small=None, big=True,
      hints=None, approach="", tl=2, kind=None, tier=None, ntests=8):
    P.append(dict(title=title, topic=topic, sub=sub, diff=diff, st=st, sol=sol, gen=gen, inf=inf or (KIND[kind][0] if kind else ""),
                  outf=outf, cons=cons, samples=samples or [], brute=brute, small=small, big=big, hints=hints or [], approach=approach,
                  tl=tl, tier=tier or TIER[diff], ntests=ntests))
