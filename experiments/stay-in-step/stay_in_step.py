"""Do companions keep in step dive by dive, or did they only start together?

stay_in_step.py clall.txt --plan   records and power; never scores the true order of dives
stay_in_step.py clall.txt          the score

Records come from ../hunt-together. Rules: plan.md
"""
import sys
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "hunt-together"))
import hunt_together as h  # noqa: E402

warnings.filterwarnings("ignore")
JOIN, REST = 5, 25      # minutes: a shorter pause does not end a hunt, a longer one is a rest


def cycles(x):
    """Minutes before the first hunt, then every hunt with the pause after it as (hunt minutes, pause length)."""
    on = np.flatnonzero(x)
    cut = np.flatnonzero(np.diff(on) > JOIN)
    start, end = on[np.r_[0, cut + 1]], on[np.r_[cut, len(on) - 1]] + 1
    nxt = np.r_[start[1:], len(x)]
    return start[0], [(x[s:e], n - e) for s, e, n in zip(start, end, nxt)]


def blocks(c, rests):
    """Cycles that may trade places. With rests, only between two rests; the last cycle, cut by the record's end, stays."""
    groups, now = [], []
    for k, (_, pause) in enumerate(c[:-1]):
        now.append(k)
        if rests and pause > REST:
            groups.append(now)
            now = []
    return [g for g in [*groups, now] if g]


def lay(first, c, n):
    out = [np.zeros(first)]
    for hunt, pause in c:
        out += [hunt, np.zeros(max(int(pause), 0))]
    out = np.concatenate(out)
    return np.r_[out, np.zeros(max(0, n - len(out)))][:n]


def shuffled(x, rng, rests):
    """Same first start, same hunts and pauses, in another order. With rests, every start after a rest also keeps its time."""
    first, c = cycles(x)
    new = list(c)
    for g in blocks(c, rests):
        hunts = [c[k][0] for k in g]
        order = rng.permutation(len(g))
        if rests and c[g[-1]][1] > REST:                 # the rest itself stays last in its block
            short = [c[k][1] for k in g[:-1]]
            pauses = [short[i] for i in rng.permutation(len(short))] + [c[g[-1]][1]]
        else:
            pauses = [c[g[i]][1] for i in rng.permutation(len(g))]
        for k, i, p in zip(g, order, pauses):
            new[k] = (hunts[i], p)
    return lay(first, new, len(x))


def score(dates, rng, n, rests):
    def total(move):
        rows = []
        for pairs in dates.values():
            v = []
            for rec, s, e, clear in pairs:
                r = [(o, shuffled(x, rng, rests)) for o, x in rec] if move else rec
                v.append(h.phi((r, s, e, clear), strict=True))
            rows.append(np.nanmean(v) if np.isfinite(v).any() else np.nan)
        return np.nanmean(rows)
    got = total(False)
    null = np.array([total(True) for _ in range(n)])
    return got, null.mean(), (1 + (null >= got - 1e-12).sum()) / (n + 1), null


def coupled(pair, rng, pull):
    """Second whale: own cycles in random order, but each pause is changed to remove a share of the lag to the other's nearest start."""
    (oa, a), (ob, b) = pair[0]
    fa, ca = cycles(a)
    starts, t = [], fa + oa
    for hunt, pause in ca:
        starts.append(t)
        t += len(hunt) + pause
    starts = np.array(starts)
    first, c = cycles(shuffled(b, rng, True))
    new, t = [], first + ob
    for hunt, pause in c:
        nxt = t + len(hunt) + pause
        gap = starts[np.argmin(np.abs(starts - nxt))] - nxt
        pause = max(JOIN + 1, pause + int(round(pull * gap))) if pause <= REST and abs(gap) <= 25 else pause
        new.append((hunt, pause))
        t += len(hunt) + pause
    return ([(oa, a), (ob, lay(first, new, len(b)))], *pair[1:])


def verdict(p_first, p_rests):
    return "kept in step dive by dive" if p_rests <= .05 and p_first <= .05 else "in step only through shared starts" if p_first <= .05 else "starting together is enough"


if __name__ == "__main__":
    clicks = h.cs.read(Path(sys.argv[1]))
    rng = np.random.default_rng(20261222)
    dates = {d: v for d, v in ((d, h.minutes(clicks, g, d)) for d, g in h.NEAR.items()) if v}
    if sys.argv[2:] == ["--plan"]:
        for d, v in dates.items():
            c = [cycles(x)[1] for p in v for _, x in p[0]]
            print(f"  {d}: {len(v)} pairs, {np.mean([len(k) for k in c]):.0f} hunts a record, {np.mean([sum(q[1] > REST for q in k[:-1]) for k in c]):.1f} rests")
        for pull in (0, .25, .5, 1):
            hit = np.zeros(2)
            for _ in range(60):
                world = {d: [coupled(p, rng, pull) for p in v] for d, v in dates.items()}
                hit += [score(world, rng, 99, r)[2] <= .05 for r in (False, True)]
            print(f"  each pause removes {pull:.0%} of the lag: first start kept {hit[0] / 60:.0%}, starts after rests kept too {hit[1] / 60:.0%}")
        sys.exit()
    got = [score(dates, rng, 4999, r) for r in (False, True)]
    for name, (g, c, p, _) in zip(("first start kept", "starts after rests kept too"), got):
        print(f"  {name:28s} {g:+.3f}, own cycles in another order {c:+.3f}, p {p:.4f}")
    print("  -> " + verdict(got[0][2], got[1][2]))
