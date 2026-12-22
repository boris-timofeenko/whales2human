"""Second calculation of the main table with plain loops, no code shared. The same agent wrote both. recount.py clall.txt"""
import random
import sys
from bisect import bisect_left
from math import isnan, sqrt

DATES = {"near": {
    "119": [(("sw14_119a", 0), ("sw14_119b", 1870.17))], "061": [(("sw15_061b", 0), ("sw15_061c", 3833.84))],
    "078": [(("sw15_078a", 0), ("sw15_078b", 1224.22)), (("sw15_078a", 0), ("sw15_078c", 2466.84)),
            (("sw15_078b", 1224.22), ("sw15_078c", 2466.84)), (("sw15_078c", 2466.84), ("sw15_078d", 3053.39))],
    "090": [(("sw15_090a", 0), ("sw15_090b", 1449.72))], "091": [(("sw15_091a", 0), ("sw15_091b", 2011.47))],
    "140": [(("sw18_140a", 0), ("sw18_140b", 2093.46))], "215": [(("sw21_215a", 0), ("sw21_215b", 13570.05))],
    "254": [((x, i), (y, j)) for (x, i), (y, j) in ((("sw02_254a", 40164), ("sw02_254b", 37731)), (("sw02_254a", 40164), ("sw02_254c", 38055)),
                                                    (("sw02_254b", 37731), ("sw02_254c", 38055)))],
    "241": [(("sw19_241a", 0), ("sw19_241b", 4230))]},
    "far": {"182": [(("sw17_182a", 0), ("sw17_182b", 1283))], "186": [(("sw17_186a", 0), ("sw17_186b", 21907))]}}
want = {t for s in DATES.values() for v in s.values() for p in v for t, _ in p}
T = {t: set() for t in want}
with open(sys.argv[1]) as f:
    next(f)
    for line in f:
        _, s, t, _ = line.split()
        if t.strip('"') in want:
            T[t.strip('"')].add(float(s))
T = {t: sorted(v) for t, v in T.items()}


def twice(x, y):
    hit = set()
    for i in range(len(x) - 4):
        j = bisect_left(y, x[i] - 2.5)
        while j < len(y) - 4 and y[j] < x[i] + 2.5:
            if all(abs((x[i + q + 1] - x[i + q]) - (y[j + q + 1] - y[j + q])) < .002 for q in range(4)):
                hit.update(x[i:i + 5])
                break
            j += 1
    return hit


def build(date, k, pair):
    xs = [[s + o for s in T[t]] for t, o in pair]
    both = twice(xs[0], xs[1]), twice(xs[1], xs[0])
    marks = sorted(both[0] | both[1])
    rec = []
    for (t, o), x in zip(pair, xs):
        if t == "sw15_078c":
            x = [s for s in x if (s - o >= 16376 if k == 3 else s - o <= 16316)]
        if date == "254":
            x = [s for s in x if s >= 55200]
        count = {}
        for s in x:
            if s not in both[0] and s not in both[1]:
                count[int(s // 60)] = count.get(int(s // 60), 0) + 1
        lo, hi = int(x[0] // 60), int(x[-1] // 60)
        rec.append((lo, [int(count.get(m, 0) >= 10) for m in range(lo, hi + 1)]))
    s, e = max(r[0] for r in rec), min(r[0] + len(r[1]) for r in rec)
    if e - s < 90:
        return None
    clear = []
    for m in range(s, e):
        w = m * 60 + 30
        i = bisect_left(marks, w)
        clear.append(all(abs(w - q) >= 1200 for q in marks[max(0, i - 1):i + 1]))
    return rec, s, e, clear


def corr(p, strict, turn):
    rec, s, e, clear = p
    v = [[r[(m - lo - k) % len(r)] for m in range(s, e)] for (lo, r), k in zip(rec, turn)]
    z = [(a, b) for a, b, c in zip(*v, clear) if c or not strict]
    n = len(z)
    if n < 60:
        return float("nan")
    a, b, ab = sum(q[0] for q in z), sum(q[1] for q in z), sum(q[0] * q[1] for q in z)
    d = a * (n - a) * b * (n - b)
    return (n * ab - a * b) / sqrt(d) if d else float("nan")


def total(D, strict, rnd=None):
    rows = []
    for v in D.values():
        c = [corr(p, strict, [rnd.randrange(len(r[1])) for r in p[0]] if rnd else (0, 0)) for p in v]
        c = [q for q in c if not isnan(q)]
        if c:
            rows.append(sum(c) / len(c))
    return sum(rows) / len(rows)


rnd = random.Random(7)
for name, days in DATES.items():
    D = {d: [q for q in (build(d, k, p) for k, p in enumerate(v)) if q] for d, v in days.items()}
    for strict in (False, True):
        g = total(D, strict)
        n = [total(D, strict, rnd) >= g for _ in range(300)]
        print(f"{name:5s} {'away from shared clicks' if strict else 'all minutes':24s} {g:+.3f}, shuffles as high {sum(n)} of 300")
