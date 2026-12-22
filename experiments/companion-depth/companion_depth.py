"""Does the depth at which a companion has just been clicking tell how deep a whale hunts next?

python -I companion_depth.py clall.txt --plan   counts and planted effects, never the true pairing of hunts
python -I companion_depth.py clall.txt          the score and the checks
Definitions are in plan.md. Needs NumPy.
"""
import hashlib
import sys
from collections import defaultdict

import numpy as np

SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
# Seconds to add to each tag's own time: T-1229's plan (#996 for 2002, #429 for the measured clocks, printed starts for 2010).
CLOCK = {
    "2002-09-11": {"sw02_254a": 40164, "sw02_254b": 37731, "sw02_254c": 38055},
    "2010-08-10": {"pm10_222a": 44400, "pm10_222b": 45360},
    "2010-08-16": {"pm10_228a": 36960, "pm10_228b": 43560},
    "2014-04-29": {"sw14_119a": 0, "sw14_119b": 1870.17},
    "2015-03-02": {"sw15_061b": 0, "sw15_061c": 3833.84},
    "2015-03-19": {"sw15_078a": 0, "sw15_078b": 1224.22, "sw15_078c": 2466.84, "sw15_078d": 3053.39},
    "2015-03-31": {"sw15_090a": 0, "sw15_090b": 1449.72},
    "2015-04-01": {"sw15_091a": 0, "sw15_091b": 2011.47},
    "2018-05-20": {"sw18_140a": 0, "sw18_140b": 2093.46},
    "2021-08-03": {"sw21_215a": 0, "sw21_215b": 13570.05},
}
EXTRA = {"2003-09-10": {"sw03_253a": 0, "sw03_253b": 582.55, "sw03_253c": 2363.91}}  # a check, never in the score
NOMINAL = "2010-08-10", "2010-08-16"
AIRGUNS_END = 55200  # 15:20 local on 2002-09-11
DRAWS = 9999


def read(path, tags):
    if hashlib.file_digest(open(path, "rb"), "sha256").hexdigest() != SHA:
        sys.exit("clall.txt is not the pinned file")
    rows = defaultdict(list)
    with open(path, "rb") as f:
        next(f)
        for line in f:
            p = line.split()
            tag = p[2].strip(b'"').decode()
            if tag in tags and p[1] != b"NA" and p[3] != b"NA":
                rows[tag].append((float(p[1]), float(p[3])))
    return {t: np.array(v) for t, v in rows.items()}


def hunts(a, shift, share=0.5):
    """[(first click, last click, hunting depth, minute numbers, minute depths)] on the common clock.
    share is the quantile of the minute depths that counts as the hunting depth."""
    a = a[a[:, 1] >= 20]
    _, i = np.unique(a[:, 0], return_index=True)
    t, z = a[i, 0] + shift, a[i, 1]
    near = np.diff(t) < 0.2
    usual = ~(np.r_[False, near] | np.r_[near, False])
    t, z = t[usual], z[usual]
    joined = []
    for run in np.split(np.arange(len(t)), np.flatnonzero(np.diff(t) > 5) + 1):
        if len(run) < 10:
            continue
        if joined and t[run[0]] - t[joined[-1][1]] < 300:
            joined[-1][1] = run[-1]
        else:
            joined.append([run[0], run[-1]])
    out = []
    for s, e in joined:
        if t[e] - t[s] < 600 or np.median(z[s:e + 1]) < 200:
            continue
        k = ((t[s:e + 1] - t[s]) // 60).astype(int)
        minutes = np.unique(k)
        depth = np.array([z[s:e + 1][k == m].mean() for m in minutes])
        out.append((t[s], t[e], np.quantile(depth, share), minutes, depth, t[s] - z[s:s + 5].mean() / 1.4))
    return out


def heard(hunt, elapsed):
    """Median minute depth of a companion's hunt from minute 5 until `elapsed` seconds after its first click."""
    _, _, _, minutes, depth, _ = hunt
    ok = (minutes >= 5) & ((minutes + 1) * 60 <= elapsed)
    return np.median(depth[ok]) if ok.sum() >= 5 else np.nan


class Cases:
    def __init__(self, clicks, groups, share=0.5, recent=3600):
        self.y, self.h1, self.m3, self.date, self.who, self.when, self.info = [], [], [], [], [], [], []
        self.links = []  # per case: [(companion tag, index of its latest hunt, seconds elapsed, still clicking)]
        self.long = {}
        for date, clock in groups.items():
            H = {t: hunts(clicks[t], c, share) for t, c in clock.items()}
            if date == "2002-09-11":
                H = {t: [h for h in v if h[0] >= AIRGUNS_END] for t, v in H.items()}
            base = {t: hunts(clicks[t], c) for t, c in clock.items()}  # the cue is always the median depth
            for t in clock:
                self.long[t] = [h for h in base[t] if h[1] - h[0] >= 900
                                and (date != "2002-09-11" or h[0] >= AIRGUNS_END)]
            for b, own in H.items():
                for j in range(1, len(own)):
                    leave = own[j][5]
                    links = []
                    for a in clock:
                        begun = [k for k, h in enumerate(self.long[a]) if h[0] + 900 <= leave]
                        if a != b and begun and leave - self.long[a][begun[-1]][1] <= recent:
                            h = self.long[a][begun[-1]]
                            links.append((a, begun[-1], leave - h[0], h[1] >= leave))
                    if not links:
                        continue
                    past = [h[2] for h in own[:j]]
                    self.y.append(own[j][2])
                    self.h1.append(past[-1])
                    self.m3.append(np.mean(past[-3:]))
                    self.date.append(date)
                    self.who.append(b)
                    self.when.append(leave)
                    self.links.append(links)
        for k in "y h1 m3 when".split():
            setattr(self, k, np.array(getattr(self, k)))
        self.date, self.who = np.array(self.date), np.array(self.who)
        self.day = {t: d for d, c in groups.items() for t in c}
        # V[companion][source tag]: one row per link of this companion, one column per rotation of the source's hunts
        self.at = defaultdict(list)
        for i, links in enumerate(self.links):
            for a, k, elapsed, _ in links:
                self.at[a].append((i, k, elapsed))
        self.memo = {}

    def table(self, a, source):
        if (a, source) not in self.memo:
            L = self.long[source]
            self.memo[a, source] = np.array([[heard(L[(k + r) % len(L)], el) for r in range(len(L))]
                                             for _, k, el in self.at[a]])
        return self.memo[a, source]

    def cue(self, pick):
        """Mean over companions of the heard depth. pick(a) gives (source tag, rotation)."""
        total, n = np.zeros(len(self.y)), np.zeros(len(self.y))
        for a in self.at:
            source, r = pick(a)
            v = self.table(a, source)[:, r]
            for (i, _, _), x in zip(self.at[a], v):
                if np.isfinite(x):
                    total[i] += x
                    n[i] += 1
        with np.errstate(invalid="ignore"):
            return total / n

    def true(self):
        return self.cue(lambda a: (a, 0))

    def rotated(self, rng):
        return self.cue(lambda a: (a, rng.integers(len(self.long[a]))))

    def foreign(self, rng):
        def pick(a):
            s = rng.choice([t for t in self.long if self.day[t] != self.day[a] and len(self.long[t]) > 1])
            return s, rng.integers(len(self.long[s]))
        return self.cue(pick)


def weights(date):
    n = {d: (date == d).sum() for d in np.unique(date)}
    return np.array([1 / n[d] for d in date])


def slope(y, Z, C, w):
    """Weighted least-squares coefficient of each row of C, after the columns of Z."""
    s = np.sqrt(w)
    Q, _ = np.linalg.qr(Z * s[:, None])
    C, y = np.atleast_2d(C) * s, y * s
    C = C - (C @ Q) @ Q.T
    return (C @ (y - Q @ (Q.T @ y))) / (C ** 2).sum(1)


def own(y, h1, m3):
    return np.column_stack([np.ones(len(y)), h1, m3])


def held_out(y, Z, date, w):
    """Forecasts of each date from a fit to the others."""
    f = np.empty(len(y))
    for d in np.unique(date):
        o = date != d
        s = np.sqrt(w[o])
        f[~o] = Z[~o] @ np.linalg.lstsq(Z[o] * s[:, None], y[o] * s, rcond=None)[0]
    return f


def draws(S, kind, n, seed):
    rng = np.random.default_rng(seed)
    return np.array([getattr(S, kind)(rng) for _ in range(n)])


def tail(real, null):
    return (1 + (null >= real - 1e-12).sum()) / (1 + len(null))


def clean(S, *cues):
    """Cases with a finite cue in every array given."""
    return np.all([np.isfinite(np.atleast_2d(c)).all(0) for c in cues], axis=0)


def plan(S):
    print("date        cases  listener:cases/hunts used as companion")
    for d in np.unique(S.date):
        m = S.date == d
        print(d, f"{m.sum():5d}  ", " ".join(f"{t}:{(S.who == t).sum()}/{len(S.long[t])}" for t in S.long if S.day[t] == d))
    print("all        ", len(S.y), " links", sum(map(len, S.links)),
          " companion still clicking at departure", sum(l[3] for L in S.links for l in L))
    R = draws(S, "rotated", 2000, 11)
    ok = clean(S, R)
    print("cases that keep a cue under every rotation:", ok.sum(), " lost:", (~ok).sum())
    # Planted effects. A random wrong rotation plays the true cue; the listener's later history moves with it.
    rng = np.random.default_rng(12)
    w = weights(S.date[ok])
    R = R[:, ok]
    print("planted metres per metre | mean estimate | p <= .05 | upper 95% bound below 0.2")
    for b in 0, .1, .2, .3, .4, .5:
        hits = low = 0
        est = []
        for _ in range(300):
            c = R[rng.integers(len(R))]
            y, h1, m3 = replay(S, ok, c, b)
            Z = own(y, h1, m3)
            real = slope(y, Z, c, w)[0]
            null = slope(y, Z, R, w)
            hits += tail(real, null) <= .05
            est.append(real)
            low += tail(-(real - .2), -(null - .2 * slope(c, Z, R, w))) <= .05
        print(f"{b:24.1f} | {np.mean(est):13.2f} | {hits / 3:7.0f}% | {low / 3:6.0f}%")


def replay(S, ok, c, b):
    """Add b times the cue (about its mean for that listener) to each hunt and rebuild the histories."""
    y, who = S.y[ok].copy(), S.who[ok]
    h1, m3 = S.h1[ok].copy(), S.m3[ok].copy()
    for t in np.unique(who):
        i = np.flatnonzero(who == t)
        add = b * (c[i] - c[i].mean())
        y[i] += add
        for n, k in enumerate(i):
            if n:
                h1[k] += add[n - 1]
                m3[k] += add[max(0, n - 3):n].sum() / 3
    return y, h1, m3


def test(S, n=DRAWS, extra=None, ok=None, say=None):
    c = S.true()
    R, F = draws(S, "rotated", n, 1), draws(S, "foreign", n, 2)
    good = clean(S, c, R)
    if ok is not None:
        good &= ok
    F = F[:, good]
    F = np.where(np.isfinite(F), F, np.nanmean(F))
    c, R, y, date = c[good], R[:, good], S.y[good], S.date[good]
    w, Z = weights(date), own(y, S.h1[good], S.m3[good])
    if extra is not None:
        Z = np.column_stack([Z, extra[good]])
    b, nr, nf = slope(y, Z, c, w)[0], slope(y, Z, R, w), slope(y, Z, F, w)
    out = dict(n=good.sum(), dates=len(set(date)), b=b, rot=nr.mean(), p1=tail(b, nr), p2=tail(b, nf), good=good)
    if say:
        print(f"{say:46s} n {out['n']:3d}  slope {b:+.3f}  rotated mean {out['rot']:+.3f}  p1 {out['p1']:.4f}  p2 {out['p2']:.4f}")
    return out, c, R, F, y, date, w, Z


def score(clicks):
    S = Cases(clicks, CLOCK)
    out, c, R, F, y, date, w, Z = test(S, say="PRIMARY ten dates")
    b, null = out["b"], slope(y, Z, R, w)
    grid = np.arange(-1.5, 1.501, .01)
    k = slope(c, Z, R, w)
    inside = [g for g in grid if tail(b - g, null - g * k) > .025 and tail(-(b - g), -(null - g * k)) > .025]
    print(f"95% interval {min(inside):+.2f} to {max(inside):+.2f} metres per metre")
    up = [g for g in grid if tail(-(b - g), -(null - g * k)) > .05]
    print(f"one-sided 95% upper bound {max(up):+.2f}")
    f0, f1 = held_out(y, Z, date, w), held_out(y, np.column_stack([Z, c]), date, w)
    e0, e1 = abs(y - f0), abs(y - f1)
    print(f"held-out mean error, dates equal: own history {np.average(e0, weights=w):.2f} m, with the companion "
          f"{np.average(e1, weights=w):.2f} m, gain {np.average(e0 - e1, weights=w):+.2f} m; last hunt repeated "
          f"{np.average(abs(y - Z[:, 1]), weights=w):.2f} m")
    g = [np.average(e0 - abs(y - held_out(y, np.column_stack([Z, r]), date, w)), weights=w) for r in R[:999]]
    print(f"gain with rotated hunts: mean {np.mean(g):+.2f} m, share at least as large {tail(np.average(e0 - e1, weights=w), np.array(g)):.3f}")
    toward = lambda q: ((q - Z[:, 1]) * (y - Z[:, 1]) > 0)
    tr = np.array([toward(r).sum() for r in R])
    print(f"moved from its last depth towards the companion: {toward(c).sum()} of {len(y)}, rotated {tr.mean():.1f}, p {tail(toward(c).sum(), tr):.4f}")
    print("\ndate         n  slope  toward/expected   mean error own -> with companion   slope without this date")
    for d in np.unique(date):
        m = date == d
        one = slope(y[m], Z[m], c[m], w[m])[0] if m.sum() > 5 else np.nan
        print(f"{d} {m.sum():3d} {one:+6.2f}  {toward(c)[m].sum():3d}/{np.mean([toward(r)[m].sum() for r in R[:2000]]):5.1f}"
              f"        {e0[m].mean():6.1f} -> {e1[m].mean():6.1f}            {slope(y[~m], Z[~m], c[~m], weights(date[~m]))[0]:+.3f}")
    p1 = out["p1"]
    drop = min(slope(y[date != d], Z[date != d], c[date != d], weights(date[date != d]))[0] for d in np.unique(date))
    gain = np.average(e0 - e1, weights=w)
    if p1 <= .05 and gain > 0 and drop > 0:
        v = "SUPPORTED on reused recordings: the companion's latest hunt adds to the listener's own history"
    elif out["p2"] <= .05 and gain > 0:
        v = "SHARED DAY ONLY: whales of one day share a depth, the latest hunt adds nothing shown"
    elif max(up) < .2:
        v = "FAILED: a pull of 0.2 or more is excluded"
    else:
        v = "NOT SHOWN: and a pull of 0.2 is not excluded"
    print("VERDICT", v)

    print("\nChecks, never deciding")
    hour = np.zeros((len(S.y), len(CLOCK)))
    for i, d in enumerate(CLOCK):
        m = S.date == d
        hour[m, i] = (S.when[m] - S.when[m].mean()) / 3600
    test(S, extra=hour, say="own straight trend through each day")
    still = np.array([all(l[3] for l in L) for L in S.links])
    gone = np.array([not any(l[3] for l in L) for L in S.links])
    test(S, ok=still, say="companion still clicking at departure")
    test(S, ok=gone, say="companion already silent at departure")
    test(S, ok=~np.isin(S.date, NOMINAL), say="without the two nominal clocks")
    test(S, ok=np.char.startswith(S.who, "sw1"), say="Dominica only")
    test(S, ok=~np.isin(S.who, ["sw15_078d"]), say="without listener 078d")
    test(Cases(clicks, CLOCK, share=.9), say="listener's deep edge (90% of minutes)")
    test(Cases(clicks, CLOCK, recent=1800), say="companion heard within 30 minutes")
    test(Cases(clicks, {**CLOCK, **EXTRA}), say="with 2003-09-10")


if __name__ == "__main__":
    allday = {**CLOCK, **EXTRA}
    clicks = read(sys.argv[1], {t for c in allday.values() for t in c})
    plan(Cases(clicks, CLOCK)) if "--plan" in sys.argv else score(clicks)
