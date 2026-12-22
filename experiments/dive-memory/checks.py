"""The three follow-ups named in the plan, and more chosen after the score. checks.py clall.txt"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dive_memory as d  # noqa: E402

data = d.load(sys.argv[1])
rng = np.random.default_rng(20261222)
N = 1999


def flat(x):
    """Ranks with a straight line through the day taken out."""
    r = d.ranks(x)
    k = np.arange(r.shape[-1]) - (r.shape[-1] - 1) / 2
    r = r - (r @ k / (k @ k))[..., None] * k
    return r / np.maximum(r.std(-1, keepdims=True), 1e-9)


def test(series, shape=d.ranks, lag=1):
    def like(r):
        return (r[..., lag:] * r[..., :-lag]).mean(-1)
    real = np.mean([like(shape(x)) for x in series])
    null = np.mean([like(shape(rng.permuted(np.tile(x, (N, 1)), axis=1))) for x in series], 0)
    return f"{real:+.2f} vs {null.mean():+.2f}, p {(1 + (null >= real - 1e-12).sum()) / (N + 1):.4f}"


def trend(series):
    def slope(r):
        k = np.linspace(-1, 1, r.shape[-1])
        return (r * k).sum(-1) / np.sqrt((k * k).sum() * r.shape[-1])
    real = np.array([slope(d.ranks(x)) for x in series])
    null = np.array([slope(d.ranks(rng.permuted(np.tile(x, (N, 1)), axis=1))) for x in series])
    a, b = abs(real.mean()), np.abs(null.mean(0))
    return f"mean {real.mean():+.2f}, two-sided p {(1 + (b >= a).sum()) / (N + 1):.4f}, up in {(real > 0).sum()} of {len(real)}"


north = {t for t in data if t.startswith(d.cs.NORWAY)}
for q in d.TARGETS:
    s = {t: v[q] for t, v in data.items()}
    print(q)
    print("  line through the day taken out:", test(s.values(), flat))
    print("  common trend through the day:  ", trend(s.values()))
    print("  off Norway:", test([x for t, x in s.items() if t in north]), "| warm water:", test([x for t, x in s.items() if t not in north]))
    print("  two dives back:", test([x for x in s.values() if len(x) >= 5], lag=2), "| three:", test([x for x in s.values() if len(x) >= 6], lag=3))
    print("  tags with 8 dives or more:", test([x for x in s.values() if len(x) >= 8]))

print("forecast of the next dive on dates left out, from the third dive of the tag on. Error is root mean square, each date weighs the same")
for q, unit, by in (("length", "min", 60), ("pause", "min", 60), ("depth", "m", 1)):
    rows = []
    for i, (t, v) in enumerate(data.items()):
        x = v[q] / by
        if q == "pause":
            x = np.log(x)
        rows += [(i, t in north, x[k], x[:k].mean(), x[k - 1]) for k in range(2, len(x))]
    i, n, y, mean, last = np.array(rows, float).T
    w = 1 / np.bincount(i.astype(int))[i.astype(int)]
    one = np.ones(len(y))
    models = {"other whales of the region": [one, n], "+ own earlier mean": [one, n, mean], "+ last dive": [one, n, last], "+ both": [one, n, mean, last]}
    err = {}
    for name, cols in models.items():
        X, out = np.stack(cols, 1), np.zeros(len(y))
        for j in np.unique(i):
            a, h = i != j, i == j
            r = np.sqrt(w[a])[:, None]
            out[h] = X[h] @ np.linalg.lstsq(X[a] * r, (y[a, None] * r)[:, 0], rcond=None)[0]
        err[name] = np.array([((y - out)[i == j] ** 2).mean() for j in np.unique(i)])
    b = rng.integers(len(np.unique(i)), size=(4999, len(np.unique(i))))
    gain = 1 - err["+ both"][b].mean(1) / err["+ own earlier mean"][b].mean(1)
    label = "log minutes" if q == "pause" else unit
    print(f"  {q} ({label}, {len(y)} dives): " + ", ".join(f"{k} {np.sqrt(e.mean()):.2f}" for k, e in err.items())
          + f". Last dive on top of the mean removes {1 - err['+ both'].mean() / err['+ own earlier mean'].mean():.0%} of squared error (95% {np.quantile(gain, .025):.0%} to {np.quantile(gain, .975):.0%})")

print("every tag left out in turn, largest p:")
for q in d.TARGETS:
    x = [d.ranks(v[q]) for v in data.values()]
    real = np.array([(r[1:] * r[:-1]).mean() for r in x])
    null = np.array([(lambda r: (r[:, 1:] * r[:, :-1]).mean(1))(rng.permuted(np.tile(r, (N, 1)), axis=1)) for r in x])
    p = [(1 + ((null.sum(0) - null[k]) >= real.sum() - real[k] - 1e-9).sum()) / (N + 1) for k in range(len(x))]
    print(f"  {q}: {max(p):.4f}")

gulf = {t for t in data if t.startswith(("sw01", "sw02", "sw03"))}
print(f"without Norway and without 2001 to 2003, when air guns were studied: {len(set(data) - north - gulf)} tags")
for q in d.TARGETS:
    print(f"  {q}:", test([v[q] for t, v in data.items() if t not in north | gulf]))
