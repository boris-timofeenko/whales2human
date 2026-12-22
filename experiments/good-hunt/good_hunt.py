"""After a hunt with many feeding buzzes, does a whale hunt at the same depth again?

good_hunt.py clall.txt --plan   who qualifies and power on made-up worlds; never relates buzzes to true depth changes
good_hunt.py clall.txt          the score

Hunts come from ../companion-stop. Prints no click times. Rules: plan.md
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "companion-stop"))
import companion_stop as cs  # noqa: E402

FAST, RUN, APART = .1, 10, 1.0      # a buzz: 10 gaps in a row under 0.1 s; runs closer than 1 s are one buzz
LEAST, TYPICAL = 5, 4               # hunts a tag must give; buzzes in its median hunt, or its list holds no buzzes
TWICE = {"sw19_248b"}               # second tag on one whale (#164)


def buzzes(t):
    edge = np.diff(np.r_[0, np.diff(t) < FAST, 0].astype(int))
    a, b = np.flatnonzero(edge == 1), np.flatnonzero(edge == -1)
    a, b = a[b - a >= RUN], b[b - a >= RUN]
    if len(a) == 0:
        return np.array([])
    return t[a[np.r_[True, t[a[1:]] - t[b[:-1]] > APART]]]


def hunts(t, z):
    """Buzzes per hour, and median depth of the usual clicks, for every whole hunt in order. NaN keeps the place of a hunt cut short."""
    w, b = cs.Whale(t, z), buzzes(t)
    gap = np.r_[9, np.diff(t), 9]
    usual = (gap[:-1] > .2) & (gap[1:] > .2)
    tu, zu = t[usual], z[usual]
    rate, depth = [], []
    for k in np.flatnonzero(w.hunt):
        i, j = np.searchsorted(tu, [w.start[k], w.end[k]])
        n = ((b >= w.start[k]) & (b <= w.end[k])).sum()
        rate.append(n / (w.end[k] - w.start[k]) * 3600 if w.whole[k] else np.nan)
        depth.append(np.nanmedian(zu[i:j + 1]))
    return np.array(rate), np.array(depth)


def load(path):
    clicks, out = cs.read(Path(path)), {}
    for tag, (t, z) in clicks.items():
        if tag in TWICE or len(t) < 100:
            continue
        w, b = cs.Whale(t, z), buzzes(t)
        n = [((b >= s) & (b <= e)).sum() for s, e, k in zip(w.start, w.end, w.whole) if k]
        if len(n) >= LEAST and np.median(n) >= TYPICAL:
            out[tag] = hunts(t, z)
    return out


def nearness(depth, step=1):
    """How much nearer in depth the next hunt (step 1) or the one before (step -1) is than the whale's other hunts of the day."""
    n, out = len(depth), np.full(len(depth), np.nan)
    for k in range(n):
        if 0 <= k + step < n:
            far = np.abs(depth - depth[k])
            rest = [j for j in range(n) if j not in (k, k + step)]
            out[k] = far[rest].mean() - far[k + step]
    return out


def ranks(x):
    r = np.argsort(np.argsort(x, -1), -1).astype(float)
    r -= r.mean(-1, keepdims=True)
    return r / r.std(-1, keepdims=True)


def score(tags, rng, step=1, n=4999):
    """Rank correlation of buzz rate and nearness within a tag, averaged over tags of a date, then over dates.
    Chance: the buzz rates of a whale's hunts in random order."""
    real, null = {}, {}
    for tag, (rate, depth) in tags.items():
        near = nearness(depth, step)
        ok = np.isfinite(rate) & np.isfinite(near)
        if ok.sum() < 4:
            continue
        x, y = ranks(rate[ok]), ranks(near[ok])
        real.setdefault(tag[:8], []).append((x * y).mean())
        null.setdefault(tag[:8], []).append((rng.permuted(np.tile(x, (n, 1)), axis=1) * y).mean(1))
    got = np.mean([np.mean(v) for v in real.values()])
    chance = np.mean([np.mean(v, 0) for v in null.values()], 0)
    return got, (1 + (chance >= got - 1e-12).sum()) / (n + 1), len(real)


def verdict(p):
    return "a good hunt is followed by the same depth" if p <= .05 else "not shown"


def main():
    tags, rng = load(sys.argv[1]), np.random.default_rng(20261222)
    north = [t for t in tags if t.startswith(cs.NORWAY)]
    print(f"  {len(tags)} tags on {len({t[:8] for t in tags})} dates, {sum(np.isfinite(r).sum() for r, _ in tags.values())} whole hunts; {len(north)} tags off Norway")
    if sys.argv[2:] == ["--plan"]:
        for pull in (0, .25, .5, .75, 1):
            hit = 0
            for _ in range(200):
                world = {}
                for t, (rate, depth) in tags.items():
                    d, good = rng.permutation(depth), np.nan_to_num(rate, nan=np.nanmedian(rate))
                    good = np.argsort(np.argsort(good)) / (len(good) - 1)
                    for k in range(len(d) - 1):
                        d[k + 1] += pull * good[k] * (d[k] - d[k + 1])
                    world[t] = rate, d
                hit += score(world, rng, n=299)[1] <= .05
            print(f"  after its best hunt a whale covers {1 - pull:.0%} of the usual depth change: found in {hit / 200:.0%} of 200")
        return
    got, p, dates = score(tags, rng)
    print(f"  buzz rate against nearness of the next hunt: {got:+.3f} over {dates} dates, p {p:.4f}  -> {verdict(p)}")


if __name__ == "__main__":
    main()
