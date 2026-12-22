"""After the score came out with the opposite sign: is 'a good hunt is followed by a different depth' robust? opposite.py clall.txt"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import good_hunt as g  # noqa: E402

rng = np.random.default_rng(20261222)
N = 4999
tags = g.load(sys.argv[1])
clicks = g.cs.read(Path(sys.argv[1]))
length = {}
for t in tags:
    w = g.cs.Whale(*clicks[t])
    length[t] = (w.end - w.start)[w.hunt]


def run(name, x_of, y_of, given=lambda t: []):
    """Two-sided p. Ranks of anything in 'given' are taken out of both sides first."""
    real, null = {}, {}
    for t in tags:
        x, y, z = x_of(t), y_of(t), given(t)
        ok = np.isfinite(x) & np.isfinite(y)
        if ok.sum() < 4 + len(z):
            continue
        x, y = g.ranks(x[ok]), g.ranks(y[ok])
        if z:
            Z = np.stack([g.ranks(v[ok]) for v in z], 1)
            x, y = (v - Z @ np.linalg.lstsq(Z, v, rcond=None)[0] for v in (x, y))
            x, y = x / x.std(), y / y.std()
        real.setdefault(t[:8], []).append((x * y).mean())
        null.setdefault(t[:8], []).append((rng.permuted(np.tile(x, (N, 1)), axis=1) * y).mean(1))
    each = np.array([np.mean(v) for v in real.values()])
    chance = np.mean([np.mean(v, 0) for v in null.values()], 0)
    print(f"  {name:62s} {each.mean():+.3f}, two-sided p {(1 + (np.abs(chance) >= abs(each.mean()) - 1e-12).sum()) / (N + 1):.4f}, below zero on {(each < 0).sum()} of {len(each)} dates")


rate, depth = (lambda t: tags[t][0]), (lambda t: tags[t][1])
near = lambda t: g.nearness(depth(t))  # noqa: E731


def share(t):
    d = depth(t)
    far = np.array([np.mean([abs(d[k] - d[j]) for j in range(len(d)) if j not in (k, k + 1)]) for k in range(len(d))])
    return near(t) / far


def change(t):
    return np.r_[np.diff(depth(t)), np.nan]


run("buzzes per hour, nearness of the next hunt", rate, near)
run("  with depth of the hunt taken out", rate, near, lambda t: [depth(t)])
run("  with depth and length of the hunt taken out", rate, near, lambda t: [depth(t), length[t]])
run("  number of buzzes instead of the rate", lambda t: rate(t) * length[t], near)
run("  nearness as a share of the usual distance", rate, share)
run("  plain change of depth, sign reversed", rate, lambda t: -np.abs(change(t)))
run("  plain change of depth, distance from the median taken out", rate, lambda t: -np.abs(change(t)), lambda t: [np.abs(depth(t) - np.median(depth(t)))])
run("buzzes per hour, going deeper next", rate, change, lambda t: [depth(t)])
run("buzzes per hour, depth of the same hunt", rate, depth)
run("buzzes per hour, length of the same hunt", rate, lambda t: length[t])
run("buzzes per hour of the next hunt, nearness to it", lambda t: np.r_[rate(t)[1:], np.nan], near)
