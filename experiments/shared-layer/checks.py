"""Attempts to explain the score away, all chosen after it.  python -I checks.py clall.txt"""
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shared_layer as sl  # noqa: E402

H = sl.load(sys.argv[1])
rng = np.random.default_rng(sl.SEED)
Z = {t: h[:, 2] for t, h in H.items()}
one = {t: z[None] for t, z in Z.items()}
NORTH = "sw17", "sw19"


def even(L, D):
    """Every pair counts the same, so the wide depth range off Norway cannot dominate."""
    n, d = sl.parts(L, D)
    return (n / d).mean(0)


print("EACH PAIR COUNTS THE SAME")
for name, sets in (("Together", sl.TOGETHER), ("Apart", sl.APART), ("Apart, 5 to 65 km", sl.FAR), ("Apart, few shared sounds", sl.QUIET)):
    L = sl.links(H, sets)
    got, null = even(L, one)[0], even(L, sl.turned(Z, rng, 9999))
    print("%-28s %2d pairs  %+.2f  p %.4f" % (name, len(L), got, (1 + (null >= got - 1e-12).sum()) / 10000))

print("\nPAIRS APART, matched hunts of the thinner side and agreement")
L = sl.links(H, sl.APART)
n, d = sl.parts(L, one)
for (date, a, b), w, r in zip(L, L.values(), (n / d)[:, 0]):
    print("%s %s/%s  %d  %+.2f" % (date, a, b[-1], min(w.any(0).sum(), w.any(1).sum()), r))

# Two whales of different dates never met. Their records are laid over each other from tag-on, as tagging and trends of the day would be.
print("\nSTRANGERS FROM DIFFERENT DATES, records laid over each other from tag-on")
own = {t: np.c_[h[:, 0] - sl.CLOCK[t], h[:, 1] - sl.CLOCK[t], h[:, 2]] for t, h in H.items()}
for name, group in (("warm water", [t for t in own if not t.startswith(NORTH)]), ("off Norway", [t for t in own if t.startswith(NORTH)])):
    pairs = [(a, b) for a, b in combinations(sorted(group), 2) if a[:8] != b[:8] and {a[:8], b[:8]} != {"sw19_254", "sw19_255"}]
    S = sl.links(own, {"%s/%s" % p: [p] for p in pairs})
    for label, f in (("weighted", sl.agree), ("even", even)):
        got, null = f(S, one)[0], f(S, sl.turned(Z, rng, 1999))
        print("%s, %-8s %3d pairs  %+.3f  p %.4f" % (name, label, len(S), got, (1 + (null >= got - 1e-12).sum()) / 2000))

print("\nA STRAIGHT TREND OF THE DAY TAKEN OUT OF EACH WHALE")
flat = {t: z - np.polyval(np.polyfit(h[:, 0], z, 1), h[:, 0]) if len(z) > 3 else z for (t, h), z in zip(H.items(), Z.values())}
for name, sets in (("Together", sl.TOGETHER), ("Apart", sl.APART)):
    L = sl.links(H, sets)
    got, _, p = sl.test(L, flat, rng)
    print("%-28s %+.2f  p %.4f" % (name, got, p))

# What strangers share, and what is left of Together without it. The curve comes from other dates only.
print("\nTHE COURSE OF THE DAY THAT STRANGERS SHARE, warm water")
warm = [t for t in own if not t.startswith(NORTH) and len(own[t]) >= 3]
hour = {t: own[t][:, :2].mean(1) / 3600 for t in warm}
dev = {t: Z[t] - Z[t].mean() for t in warm}
EDGE = np.array([0, 1, 2, 3, 4, 6, 8, 12, 30.])
for lo, hi in zip(EDGE, EDGE[1:]):
    m = [dev[t][(hour[t] >= lo) & (hour[t] < hi)].mean() for t in warm if ((hour[t] >= lo) & (hour[t] < hi)).any()]
    print("%4.0f to %2.0f h after tag-on: %+4.0f m against the whale's own mean, %d whales" % (lo, hi, np.mean(m), len(m)))


def course(t):
    """Mean deviation of whales of other dates within an hour and a half of the same time after tag-on."""
    x = np.concatenate([hour[u] for u in warm if u[:8] != t[:8]])
    y = np.concatenate([dev[u] for u in warm if u[:8] != t[:8]])
    return np.array([y[np.abs(x - h) <= 1.5].mean() if (np.abs(x - h) <= 1.5).sum() >= 8 else 0 for h in hour[t]])


left = {t: (Z[t] - course(t) if t in warm else Z[t]) for t in Z}
W = {k: w for k, w in sl.links(H, sl.TOGETHER).items() if not k[1].startswith(NORTH)}
for name, D in (("Together in warm water", Z), ("the same without the course of strangers", left)):
    got, _, p = sl.test(W, D, rng)
    n, d = sl.parts(W, {t: z[None] for t, z in D.items()})
    print("%-42s %2d pairs  %+.2f  p %.4f   (each pair the same %+.2f)" % (name, len(W), got, p, (n / d).mean()))

# Whales of one date are not independent, so the course is counted again with one number per date.
print("\nTHE SAME COURSE, one slope per date (mean over its whales, at least 4 hunts each)")
for name, north in (("warm water", False), ("off Norway", True)):
    by = {}
    for t in own:
        if t.startswith(NORTH) == north and len(own[t]) >= 4:
            by.setdefault(t[:8], []).append(np.polyfit(own[t][:, 0] / 3600, Z[t], 1)[0])
    v = np.array([np.mean(x) for x in by.values()])
    boot = v[rng.integers(len(v), size=(9999, len(v)))].mean(1)
    signs = rng.choice([-1, 1], size=(9999, len(v))) @ np.abs(v) / len(v)
    print("%s: %+.1f m per hour (95%% %+.1f to %+.1f), shallower on %d of %d dates, sign-flip p %.4f, median %+.1f" % (
        name, v.mean(), *np.quantile(boot, [.025, .975]), (v < 0).sum(), len(v), (1 + (np.abs(signs) >= abs(v.mean())).sum()) / 10000, np.median(v)))

# After @yesetsissenov's review of #1401. near.py shows which pairs share more clicks than wrong clocks give.
print("\nWHAT CARRIES THE SCORE")
T, A = sl.links(H, sl.TOGETHER), sl.links(H, sl.APART)
WEAK = {("sw02_254a", "sw02_254b"), ("sw02_254a", "sw02_254c"), ("sw02_254b", "sw02_254c"), ("pm10_222a", "pm10_222b"),
        ("pm10_228a", "pm10_228b"), ("sw15_078a", "sw15_078c"), ("sw15_078a", "sw15_078d")}
LESS = WEAK | {("sw18_140a", "sw18_140b"), ("sw21_215a", "sw21_215b")}
n, d = (v[:, 0] for v in sl.parts(T, one))
print("241a/b has %.0f%% of the weight of Together" % (100 * d[[k[1] == "sw19_241a" for k in T]].sum() / d.sum()))
for name, keep in (("241a/b alone", lambda p: p[0] == "sw19_241a"), ("the other 14 pairs", lambda p: p[0] != "sw19_241a"),
                   ("8 pairs that clearly share clicks", lambda p: p not in WEAK), ("6 pairs above every wrong clock", lambda p: p not in LESS),
                   ("7 pairs that do not", lambda p: p in WEAK)):
    L = {k: w for k, w in T.items() if keep(k[1:])}
    got, _, p = sl.test(L, Z, rng)
    e, null = even(L, one)[0], even(L, sl.turned(Z, rng, 9999))
    print("%-34s %2d pairs  %+.2f  p %.4f   each pair the same %+.2f  p %.4f" % (name, len(L), got, p, e, (1 + (null >= e - 1e-12).sum()) / 10000))
n, d = (v[:, 0] for v in sl.parts(A, one))
for q in sorted({k[0] for k in A}):
    m = np.array([k[0] == q for k in A])
    print("apart, %s  %d pairs  %+.2f  %2.0f%% of the weight" % (q, m.sum(), n[m].sum() / d[m].sum(), 100 * d[m].sum() / d.sum()))
