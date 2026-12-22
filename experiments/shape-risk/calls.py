"""Inputs for the common B2 estimand. Wall clocks within each REC only."""

import csv
import io
import sys
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import accumulate
from math import log
from statistics import median

import numpy as np
from pins import checked

TAG_GROUPS = (
    ("sw091b", "sw091a"),
    ("sw097a",),
    ("sw100b", "sw100a"),
    ("sw115b",),
    ("sw133b", "sw133a"),
    ("sw134a",),
)
MS = 10000  # 100 ns


def ticks(s):
    x = F(s) * 10**7
    if x.denominator != 1:
        raise ValueError("inexact tick")
    return x.numerator


@dataclass(frozen=True)
class Call:
    row: int
    role: int
    marks: tuple

    def gap(self, k):
        return self.marks[k] - self.marks[k - 1]

    @property
    def start(self):
        return self.marks[0]


def read_exact(path):
    out = defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            gaps = [ticks(r["ICI" + str(k)]) for k in range(1, int(r["nClicks"]))]
            assert all(g > 0 for g in gaps)
            seq = tuple(accumulate(gaps, initial=ticks(r["TsTo"])))
            out[r["REC"]].append(Call(i, int(r["Whale"]), seq))
    return {name: sorted(g, key=lambda a: (a.start, a.row)) for name, g in out.items()}


def activity(calls, q):
    """All prefix features beyond those of #1301. q supplies only row IDs here."""
    byid = {v.row: v for v in calls}
    p, a, b = (byid[u.row] for u in (q.p, q.a, q.b))
    time = b.marks[1]
    assert a.marks[2] < b.start
    # Earliest conflicting mark on another line for each of the first three marks.
    # Checking only up to the requested deadline stops future collisions leaking in.
    history = [v for v in calls if v.start <= time]
    collisions = {}

    def clean(c, n, end):
        key = c.row, n, end
        if key not in collisions:
            from bisect import bisect_left

            ok = True
            for mark in c.marks[:n]:
                k = bisect_left(timeline, (mark - 2 * MS,))
                while k < len(timeline) and timeline[k][0] <= min(end, mark + 2 * MS):
                    if timeline[k][1] != c.row:
                        ok = False
                        break
                    k += 1
                if not ok:
                    break
            collisions[key] = ok
        return collisions[key]

    timeline = sorted((t, c.row) for c in history for t in c.marks if t <= time)
    pos = {v.row: i for i, v in enumerate(history)}
    adjacent = pos[p.row] + 1 == pos[a.row] == pos[b.row] - 1
    spaces = (
        adjacent
        and a.start - p.start <= 5000 * MS
        and a.start - p.marks[2] >= 100 * MS
        and min(b.role, a.role) > 0
    )
    M_ok = (
        spaces
        and b.start - a.start <= 5000 * MS
        and b.start - a.marks[2] >= 100 * MS
        and all(clean(v, n, time) for v, n in ((p, 3), (a, 3), (b, 2)))
    )
    H_ok = spaces and clean(p, 3, a.marks[2]) and clean(a, 3, a.marks[2])
    past = [
        v for v in history if len(v.marks) >= 3 and v.marks[2] < a.start and clean(v, 3, a.marks[2])
    ]
    A = [v for v in past if v.role == a.role]
    B = [v for v in past if v.role == b.role]
    H = -1
    if H_ok and min(len(A), len(B)) >= 3:

        def unusual(k):
            z = [log(v.gap(k)) for v in A]
            ctr = median(z)
            return (
                abs(log(a.gap(k)) - ctr)
                >= max(log(1.25), 2 * median(abs(u - ctr) for u in z)) - 1e-12
            )

        H = int(unusual(1) or unusual(2))
    # #1305 distance uses exact printed intervals in ms and duplicate B1.
    vals = (b.gap(1), b.gap(1), p.gap(1), p.gap(2), a.start - p.start, b.start - a.start)
    prior = tuple((v.gap(1), v.gap(2)) for v in B)
    return a.gap(1), b.gap(1), tuple(log(v / MS) for v in vals), M_ok, H, prior


def panel_index(catalog, letters="bbb"):
    keep = set()
    for names in TAG_GROUPS:
        if len(names) == 1:
            keep.add(names[0])
        else:
            keep.add(names[0][:5] + letters[0])
            letters = letters[1:]
    return np.flatnonzero(np.isin(catalog.tags, list(keep)))


def dayweights(days):
    _, ii, n = np.unique(days, return_inverse=True, return_counts=True)
    return 1 / (len(n) * n[ii])


class Catalog:
    def __init__(self, path):
        self.ref = checked("third_click.py", "risk-availability/quick.py")
        sys.path.insert(0, str(self.ref / "risk-availability"))
        import quick

        with redirect_stdout(io.StringIO()):
            train, later = quick.read_panels(path)
        self.all = train + later
        self.D = tuple(sorted({q.day for q in train}))
        self.dates = np.array([q.day for q in self.all])
        self.tags = np.array([q.b.rec[:6] for q in self.all])
        self.ids = np.array([q.b.row for q in self.all])
        self.blocks = [(q.b.rec, q.a.role, q.b.role) for q in self.all]
        self.clear = np.array([q.clear() for q in self.all])
        self.F = np.array([q.features() for q in self.all], dtype=np.int64)
        self.a2 = np.array([q.a.gaps[1] for q in self.all])
        self.b2 = np.array([q.b.gaps[1] for q in self.all])
        exact = read_exact(path)
        meta = []
        br = []
        for q in self.all:
            group = exact[q.b.rec]
            f = activity(group, q)
            b = next(v for v in group if v.row == q.b.row)
            mask = [
                Call(v.row, v.role, tuple(t for t in v.marks if t <= b.marks[1]))
                for v in group
                if v.start <= b.marks[1]
            ]
            assert activity(mask, q) == f
            meta.append(f)
            br.append(5 * max(b.gap(1), b.gap(2)) >= 6 * min(b.gap(1), b.gap(2)))
        first, second, logs, ok, h, prior = zip(*meta, strict=True)
        self.A = np.array(first, dtype=np.int64)
        self.B = np.array(second, dtype=np.int64)
        self.R = np.array(br, dtype=int)
        self.Mok = np.array(ok, dtype=bool)
        self.H = np.array(h)
        self.prior = prior
        self.nhist = np.array(list(map(len, prior)))
        self.main = panel_index(self)
        self.early = np.arange(len(train))
        self.test = np.arange(len(train), len(self.all))
        assert len(self.main) == 133 and len(train) == 509 and len(later) == 177
        # Only early cases can enter either ranking. Precise row numbers break ties.
        base = self.F[self.early]
        w = np.array([1500, 600, 600, 600, 15, 6, 10_000_000])
        logs = np.array(logs)
        L = logs[self.early]
        self.rank15 = np.array(
            [np.lexsort((self.ids[self.early], np.abs(base - u) @ w)) for u in self.F]
        )
        self.rank25 = np.array(
            [np.lexsort((self.ids[self.early], np.abs(L - u).sum(axis=1))) for u in logs]
        )

    def neighbors(self, dates, query):
        valid = np.isin(self.dates[self.early], dates)

        def choose(k, order):
            cand = order[query]
            keep = valid[cand] & (self.dates[self.early][cand] != self.dates[query, None])
            res = cand[keep & (keep.cumsum(axis=1) <= k)].reshape(len(query), k)
            assert (self.dates[res] != self.dates[query, None]).all()
            return res

        return choose(15, self.rank15), choose(25, self.rank25)


def fit_step(k, y, x, days):
    """Exact finite cut search. For each capacity j keep active moments of the clipped slope."""
    from math import lcm

    counts = Counter(days)
    scale = lcm(*counts.values())
    best = (F(0), F(0), 0, 0)
    for sign in (-1, 1):
        rows = sorted(
            (
                (
                    int(sign * z),
                    int(h if sign < 0 else 15 - h),
                    int(sign * (15 * v - h)),
                    scale // counts[d],
                )
                for z, h, v, d in zip(x, k, y, days, strict=True)
                if sign * z > 0
            ),
            reverse=True,
        )
        sat = [0] * 15
        linear = [0] * 15
        quad = [0] * 15
        for j, (cut, cap, res, weight) in enumerate(rows):
            fixed = weight * cap * (2 * res - cap)
            for lo in range(15):
                if lo >= cap:
                    sat[lo] += fixed
                else:
                    linear[lo] += weight * res
                    quad[lo] += weight
            if j + 1 < len(rows) and rows[j + 1][0] == cut:
                continue
            for lo in range(15):
                a = linear[lo]
                c = quad[lo]
                if not c or a <= lo * c:
                    z = lo
                    num = sat[lo] + z * (2 * a - c * z)
                    den = 1
                elif a >= (lo + 1) * c:
                    z = lo + 1
                    num = sat[lo] + z * (2 * a - c * z)
                    den = 1
                else:
                    z = None
                    num = sat[lo] * c + a * a
                    den = c
                if num * best[0].denominator >= best[0].numerator * den:
                    v = F(z) if z is not None else F(a, c)
                    best = max(best, (F(num, den), -v, cut, sign))
    gain, neg, cut, sign = best
    return (cut, -neg * sign / 15, gain / (225 * scale * len(counts)))
