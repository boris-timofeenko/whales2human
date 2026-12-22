"""Do whales tagged side by side hunt at the same time more than their own rhythms give by chance?

hunt_together.py clall.txt --plan   records and power; never scores the true alignment
hunt_together.py clall.txt          the score

Rules: plan.md
"""
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "companion-stop"))
import companion_stop as cs  # noqa: E402

NEAR = {**cs.SHARED_CLICKS, **cs.DEPTH, "sw19_241": [{"sw19_241a": 0, "sw19_241b": 4230.0}]}
# 5 to 54 km apart (T-401). Clocks from S148M recording origins (Start_UTC - sfromtot).
FAR = {"sw17_182": [{"sw17_182a": 0, "sw17_182b": 1283.0}],
       "sw17_186": [{"sw17_186a": 0, "sw17_186b": 21907.0}]}
LEAST = 10          # clicks in a minute that count as hunting
AWAY = 1200         # seconds around a shared click left out of the stricter score


def minutes(clicks, groups, date):
    """For each pair on a date: two records of hunting by minute on one clock, and the minutes far from shared clicks."""
    out = []
    for number, g in enumerate(groups):
        for a, b in combinations(g, 2):
            ta, tb = (np.unique(clicks[t][0]) + g[t] for t in (a, b))
            twice = np.r_[cs.shared(ta, tb), cs.shared(tb, ta)]
            rec = []
            for tag, t in ((a, ta), (b, tb)):
                lo, hi = cs.SPAN.get((date, number, tag), (0, np.inf))
                own = t[(t - g[tag] >= lo) & (t - g[tag] <= hi)]
                own = own[own >= cs.QUIET.get(date, -np.inf)]
                edge = np.arange(own[0] // 60, own[-1] // 60 + 1)
                n = np.bincount((own[~np.isin(own, twice)] // 60 - edge[0]).astype(int), minlength=len(edge))
                rec.append((int(edge[0]), (n >= LEAST).astype(float)))
            s = max(r[0] for r in rec)
            e = min(r[0] + len(r[1]) for r in rec)
            if e - s >= 90:
                when = np.arange(s, e) * 60 + 30
                out.append((rec, s, e, ~near(when, twice)))
    return out


def near(when, twice):
    edge = np.r_[-np.inf, np.unique(twice), np.inf]
    k = np.searchsorted(edge[1:-1], when)
    return np.minimum(when - edge[k], edge[k + 1] - when) < AWAY


def phi(pair, shift=(0, 0), strict=False):
    rec, s, e, clear = pair
    x, y = (np.roll(r, k)[s - o:e - o] for (o, r), k in zip(rec, shift))
    if strict:
        x, y = x[clear], y[clear]
    return np.corrcoef(x, y)[0, 1] if len(x) >= 60 and x.std() and y.std() else np.nan


def score(dates, rng, n=4999, strict=False, true=None):
    """Mean over dates of the mean correlation over pairs, against each record turned round by a random amount."""
    def total(shifted):
        rows = []
        for pairs in dates.values():
            v = [phi(p, [rng.integers(len(r[1])) for r in p[0]] if shifted else (0, 0), strict) for p in pairs]
            rows.append(np.nanmean(v) if np.isfinite(v).any() else np.nan)
        return np.nanmean(rows)
    got = total(False) if true is None else true
    null = np.array([total(True) for _ in range(n)])
    return got, null.mean(), (1 + (null >= got - 1e-12).sum()) / (n + 1), null


def planted(pair, rng, share, spread):
    """The second whale hunts when the first does, in a share of the first's hunts, each moved by a random number of minutes."""
    (oa, a), (ob, b) = pair[0]
    b = np.roll(b, rng.integers(len(b)))
    new = b.copy()
    edge = np.flatnonzero(np.diff(np.r_[0, (np.convolve(a, np.ones(7), "same") > 0).astype(int), 0]))
    for i, j in zip(edge[::2], edge[1::2]):
        if rng.random() < share:
            k = int(round(rng.normal(0, spread))) + oa - ob
            lo, hi = max(i + k - 10, 0), min(j + k + 10, len(b))
            if hi > lo:
                new[lo:hi] = 0
                new[max(i + k, 0):min(j + k, len(b))] = 1
    return ([(oa, a), (ob, new)], *pair[1:])


if __name__ == "__main__":
    clicks = cs.read(Path(sys.argv[1]))
    rng = np.random.default_rng(20261222)
    near_dates = {d: minutes(clicks, g, d) for d, g in NEAR.items()}
    far_dates = {d: minutes(clicks, g, d) for d, g in FAR.items()}
    near_dates = {d: v for d, v in near_dates.items() if v}
    if sys.argv[2:] == ["--plan"]:
        for d, v in {**near_dates, **far_dates}.items():
            print(f"  {d}: {len(v)} pairs, {sum(p[2] - p[1] for p in v) / 60:.0f} pair hours, "
                  f"{sum(p[3].sum() for p in v) / 60:.0f} away from shared clicks")
        nulls = {k: score(near_dates, rng, 999, k, 0)[3] for k in (False, True)}
        for share, spread in ((0, 1), (.3, 5), (.5, 5), (.5, 10), (.7, 10), (1, 15)):
            hits = np.zeros(2)
            for _ in range(200):
                world = {d: [planted(p, rng, share, spread) for p in v] for d, v in near_dates.items()}
                for i, k in enumerate((False, True)):
                    rows = [np.nanmean([phi(p, strict=k) for p in v] + [np.nan]) for v in world.values()]
                    hits[i] += np.nanmean(rows) > np.quantile(nulls[k], .95)
            print(f"  joins {share:.0%} of hunts, give or take {spread} min: found {hits[0] / 200:.0%}, away from shared clicks {hits[1] / 200:.0%}")
        sys.exit()
    for name, dates in (("side by side", near_dates), ("5 to 54 km apart", far_dates)):
        for strict in (False, True):
            got, chance, p, _ = score(dates, rng, strict=strict)
            print(f"  {name:17s} {'away from shared clicks' if strict else 'all minutes':24s} {got:+.3f}, chance {chance:+.3f}, p {p:.4f}")
    for d, v in {**near_dates, **far_dates}.items():
        print(f"    {d}: " + ", ".join(f"{phi(p):+.2f} ({phi(p, strict=True):+.2f})" for p in v))
