"""Attempts to break the score. All chosen after it was known.

python -I checks.py clall.txt neighbours | cases | trend | planted | rest
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import companion_depth as cd  # noqa: E402

clicks = cd.read(sys.argv[1], {t for c in cd.CLOCK.values() for t in c})
S = cd.Cases(clicks, cd.CLOCK)
part = sys.argv[2]


def lagged(lag, soon=0, late=1e9):
    """The companion's hunt `lag` places from its latest one. The next one (+1) leaves the surface `soon` to `late`
    seconds after the listener did."""
    total, n = np.zeros(len(S.y)), np.zeros(len(S.y))
    for i, links in enumerate(S.links):
        for a, k, elapsed, _ in links:
            if 0 <= k + lag < len(S.long[a]):
                h = S.long[a][k + lag]
                x = cd.heard(h, elapsed)
                if lag > 0 and not soon < h[5] - S.when[i] <= late:
                    continue
                total[i] += x
                n[i] += 1
    with np.errstate(invalid="ignore"):
        return total / n


def fit(m, *cues, extra=None):
    w = cd.weights(S.date[m])
    Z = cd.own(S.y[m], S.h1[m], S.m3[m])
    if extra is not None:
        Z = np.column_stack([Z, extra[m]])
    s = np.sqrt(w)
    X = np.column_stack([Z, *[c[m] for c in cues]]) * s[:, None]
    return np.linalg.lstsq(X, S.y[m] * s, rcond=None)[0][-len(cues):]


def boot(m, f, n=4000):
    """95% interval from resampling dates."""
    rng, days = np.random.default_rng(3), np.unique(S.date[m])
    out = []
    for _ in range(n):
        i = np.concatenate([np.flatnonzero(m & (S.date == d)) for d in rng.choice(days, len(days))])
        try:
            out.append(f(i))
        except np.linalg.LinAlgError:
            pass
    return np.percentile(out, [2.5, 97.5])


c = S.true()
if part == "neighbours":
    before, after = lagged(-1), lagged(1)
    for name, other in (("one hunt earlier", before), ("next hunt, not yet begun", after),
                        ("  left 0-15 min later", lagged(1, 0, 900)), ("  left over 15 min later", lagged(1, 900))):
        m = np.isfinite(c) & np.isfinite(other)
        a, b = fit(m, c)[0], fit(m, other)[0]
        both = fit(m, c, other)
        ci = boot(m, lambda i: fit(i, c)[0] - fit(i, other)[0])
        print(f"{name:26s} cases {m.sum():3d}  latest alone {a:+.3f}  this one alone {b:+.3f}  "
              f"latest minus this {a - b:+.3f} ({ci[0]:+.2f} to {ci[1]:+.2f})  together: latest {both[0]:+.3f}, this {both[1]:+.3f}")
    m = np.isfinite(c) & np.isfinite(before) & np.isfinite(after)
    sub, R = np.isfinite(c) & np.isfinite(after), cd.draws(S, "rotated", 4999, 1)
    w, Z = cd.weights(S.date[sub]), cd.own(S.y[sub], S.h1[sub], S.m3[sub])
    null = cd.slope(S.y[sub], Z, R[:, sub], w)
    print(f"the {sub.sum()} cases with a next hunt: rotated mean {null.mean():+.3f}, latest p1 "
          f"{cd.tail(fit(sub, c)[0], null):.4f}, next p1 {cd.tail(fit(sub, after)[0], null):.4f} (against the same rotations)")
    for d in np.unique(S.date[sub]):
        q = sub & (S.date != d)
        print(f"  without {d}: latest {fit(q, c)[0]:+.3f}, next {fit(q, after)[0]:+.3f}")
    print(f"cases with all three {m.sum()}: earlier {fit(m, before)[0]:+.3f}, latest {fit(m, c)[0]:+.3f}, next {fit(m, after)[0]:+.3f}")
elif part == "cases":
    R = cd.draws(S, "rotated", 4999, 1)
    keep = np.ones(len(S.y), bool)
    print("dropping, one after another, the case whose removal lowers the slope most")
    for step in range(9):
        w, Z = cd.weights(S.date[keep]), cd.own(S.y[keep], S.h1[keep], S.m3[keep])
        b = cd.slope(S.y[keep], Z, c[keep], w)[0]
        print(f"  dropped {step}: slope {b:+.3f}  p1 {cd.tail(b, cd.slope(S.y[keep], Z, R[:, keep], w)):.4f}")
        best = min(np.flatnonzero(keep), key=lambda i: fit(keep & (np.arange(len(keep)) != i), c)[0])
        print(f"    next to go: a hunt of {S.who[best]}")
        keep[best] = False
    rank = lambda v: np.argsort(np.argsort(v)).astype(float)
    w = cd.weights(S.date)
    Z = np.column_stack([np.ones(len(S.y)), rank(S.h1), rank(S.m3)])
    b = cd.slope(rank(S.y), Z, rank(c), w)[0]
    null = cd.slope(rank(S.y), Z, np.array([rank(r) for r in R]), w)
    print(f"ranks instead of metres: slope {b:+.3f}, rotated mean {null.mean():+.3f}, p1 {cd.tail(b, null):.4f}")
    d = np.abs(S.y - S.m3)
    for lim in 100, 150, 200:
        m = d <= lim
        w, Z = cd.weights(S.date[m]), cd.own(S.y[m], S.h1[m], S.m3[m])
        b, null = cd.slope(S.y[m], Z, c[m], w)[0], cd.slope(S.y[m], Z, R[:, m], w)
        print(f"hunts within {lim} m of the listener's own recent mean: n {m.sum()}, slope {b:+.3f}, rotated {null.mean():+.3f}, p1 {cd.tail(b, null):.4f}")
elif part == "trend":
    hour = np.zeros((len(S.y), len(cd.CLOCK)))
    print("date         listener m/h  companion m/h   (straight lines through the hunts of all tags, own means removed)")
    for i, d in enumerate(cd.CLOCK):
        m = S.date == d
        hour[m, i] = (S.when[m] - S.when[m].mean()) / 3600
        t = np.concatenate([S.when[m & (S.who == q)] - S.when[m & (S.who == q)].mean() for q in np.unique(S.who[m])]) / 3600
        y, k = [np.concatenate([v[m & (S.who == q)] - v[m & (S.who == q)].mean() for q in np.unique(S.who[m])]) for v in (S.y, c)]
        print(f"{d}   {t @ y / (t @ t):+8.1f}     {t @ k / (t @ t):+8.1f}")
    R = cd.draws(S, "rotated", 4999, 1)
    w, Z = cd.weights(S.date), cd.own(S.y, S.h1, S.m3)
    one = np.column_stack([Z, hour.sum(1)])
    for name, X in ("no trend", Z), ("one trend for all dates", one), ("a trend for each date", np.column_stack([Z, hour])):
        b, null = cd.slope(S.y, X, c, w)[0], cd.slope(S.y, X, R, w)
        print(f"{name:26s} slope {b:+.3f}  rotated mean {null.mean():+.3f}  above it {b - null.mean():+.3f}  p1 {cd.tail(b, null):.4f}")
    # Can the version with a trend still see a pull? Wrong rotations play the truth.
    rng, X0 = np.random.default_rng(4), R[:1000]
    for pull in 0, .2, .3:
        hits = 0
        for _ in range(300):
            q = X0[rng.integers(len(X0))]
            y, h1, m3 = cd.replay(S, np.ones(len(S.y), bool), q, pull)
            X = np.column_stack([cd.own(y, h1, m3), hour])
            hits += cd.tail(cd.slope(y, X, q, w)[0], cd.slope(y, X, X0, w)) <= .05
        print(f"  with a trend for each date, a planted pull of {pull} is found in {hits / 3:.0f}% of trials")
elif part == "planted":
    # A world where nobody listens but every whale of a date shares one slow drift of depth. How often does the frozen test pass?
    rng = np.random.default_rng(5)
    day0 = {d: min(h[0] for t in cd.CLOCK[d] for h in S.long[t]) for d in cd.CLOCK}
    for drift in 0, 10, 20, 30:
        hits, est = 0, []
        for _ in range(200):
            T = cd.Cases.__new__(cd.Cases)
            T.__dict__.update(S.__dict__)
            T.memo, T.long = {}, {}
            k = {d: rng.normal(0, drift) for d in cd.CLOCK}
            for t, H in S.long.items():
                d, order = S.day[t], rng.permutation(len(H))
                T.long[t] = []
                for i, h in enumerate(H):  # own hunts in random order, on the true timetable, plus the drift
                    s = H[order[i]]
                    T.long[t].append((h[0], h[1], 0, s[3], s[4] + k[d] * (h[0] - day0[d]) / 3600, h[5]))
            y = S.y.copy()
            h1, m3 = S.h1.copy(), S.m3.copy()
            for t in np.unique(S.who):
                i = np.flatnonzero(S.who == t)
                base = S.y[i][rng.permutation(len(i))] + k[S.day[t]] * (S.when[i] - day0[S.day[t]]) / 3600
                y[i] = base
                past = [S.h1[i[0]]] + list(base)
                for n, q in enumerate(i):
                    h1[q], m3[q] = past[n], np.mean(past[max(0, n - 2):n + 1])
            T.y, T.h1, T.m3 = y, h1, m3
            R = cd.draws(T, "rotated", 199, rng.integers(1 << 30))
            q, w, Z = T.true(), cd.weights(T.date), cd.own(y, h1, m3)
            b = cd.slope(y, Z, q, w)[0]
            hits += cd.tail(b, cd.slope(y, Z, R, w)) <= .05
            est.append(b)
        print(f"shared drift with SD {drift:2d} m per hour, nobody listens: mean slope {np.mean(est):+.3f}, p <= .05 in {hits / 2:.0f}%")
elif part == "rest":
    # Raised by @yesetsissenov in review: what do the dives without a later hunt of the companion say?
    after, R = lagged(1), cd.draws(S, "rotated", 4999, 1)
    hour = np.zeros((len(S.y), len(cd.CLOCK)))
    for i, d in enumerate(cd.CLOCK):
        m = S.date == d
        hour[m, i] = (S.when[m] - S.when[m].mean()) / 3600
    with_next = np.isfinite(c) & np.isfinite(after)
    rest = np.isfinite(c) & ~np.isfinite(after)
    for name, m in ("a later hunt of the companion", with_next), ("no later hunt", rest):
        w, Z = cd.weights(S.date[m]), cd.own(S.y[m], S.h1[m], S.m3[m])
        for label, X in ("", Z), (", a trend for each date", np.column_stack([Z, hour[m]])):
            b, null = cd.slope(S.y[m], X, c[m], w)[0], cd.slope(S.y[m], X, R[:, m], w)
            print(f"{name + label:53s} cases {m.sum():3d}, dates {len(np.unique(S.date[m])):2d}  latest {b:+.3f}  rotated {null.mean():+.3f}  p1 {cd.tail(b, null):.4f}")
    for d in np.unique(S.date[rest]):
        print(f"  no later hunt, without {d}: latest {fit(rest & (S.date != d), c)[0]:+.3f}")
    gap = fit(rest, c)[0] - fit(with_next, c)[0]
    rng, all_, out = np.random.default_rng(6), np.flatnonzero(rest | with_next), []
    for _ in range(4999):
        pick = np.zeros(len(S.y), bool)
        pick[rng.choice(all_, rest.sum(), replace=False)] = True
        out.append(fit(pick, c)[0] - fit((rest | with_next) & ~pick, c)[0])
    out = np.abs(out)
    print(f"the two groups differ by {gap:+.3f}. Random splits into {rest.sum()} and {with_next.sum()} differ as much in {100 * (1 + (out >= abs(gap)).sum()) / 5000:.1f}%")
