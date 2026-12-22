"""The checks named in the plan, and more chosen after the score. checks.py clall.txt"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import good_hunt as g  # noqa: E402

rng = np.random.default_rng(20261222)
N = 1999
tags = g.load(sys.argv[1])


def line(name, t, step=1):
    got, p, dates = g.score(t, rng, step, N)
    print(f"  {name:46s} {got:+.3f} over {dates} dates, p {p:.4f}")


def contrast(tags):
    """Next minus before, on hunts that have both neighbours."""
    real, null = {}, {}
    for tag, (rate, depth) in tags.items():
        diff = g.nearness(depth, 1) - g.nearness(depth, -1)
        ok = np.isfinite(rate) & np.isfinite(diff)
        if ok.sum() < 4:
            continue
        x, y = g.ranks(rate[ok]), g.ranks(diff[ok])
        real.setdefault(tag[:8], []).append((x * y).mean())
        null.setdefault(tag[:8], []).append((rng.permuted(np.tile(x, (N, 1)), axis=1) * y).mean(1))
    got = np.mean([np.mean(v) for v in real.values()])
    chance = np.mean([np.mean(v, 0) for v in null.values()], 0)
    return got, (1 + (chance >= got - 1e-12).sum()) / (N + 1)


print("planned")
line("next hunt", tags)
line("hunt before", tags, -1)
print("  {:46s} {:+.3f}, p {:.4f}".format("next minus before", *contrast(tags)))
north = {t: v for t, v in tags.items() if t.startswith(g.cs.NORWAY)}
warm = {t: v for t, v in tags.items() if t not in north}
line("off Norway", north)
line("warm water", warm)
line("off Norway, hunt before", north, -1)
line("warm water, hunt before", warm, -1)
drop = [g.score({t: v for t, v in tags.items() if t[:8] != d}, rng, 1, 999)[1] for d in sorted({t[:8] for t in tags})]
print(f"  without any one date: p {min(drop):.3f} to {max(drop):.3f}")
print("after the score")
false = 0
for _ in range(1000):
    false += g.score({t: (r, rng.permutation(d)) for t, (r, d) in tags.items()}, rng, 1, 199)[1] <= .05
print(f"  false alarms with depths in random order: {false / 1000:.1%} of 1000")
line("two hunts on", tags, 2)
both = {}
for t, (r, d) in tags.items():
    both[t] = -np.abs(d - np.median(d)), r
rows = {}
for t, (typical, r) in both.items():
    ok = np.isfinite(r)
    rows.setdefault(t[:8], []).append((g.ranks(typical[ok]) * g.ranks(r[ok])).mean())
print(f"  buzz rate and being near the whale's usual depth: {np.mean([np.mean(v) for v in rows.values()]):+.3f}")
