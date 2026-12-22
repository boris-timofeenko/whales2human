"""After review of #1351: wrong clocks, each pair on its own, and the pair that was exposed to sonar. review.py clall.txt

Wrong clocks were proposed by @yesetsissenov, single pairs by the maintainer. Counts and scores only.
"""
import sys
import warnings
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hunt_together as h  # noqa: E402

warnings.filterwarnings("ignore")
SONAR = 29414       # s on the clock of sw19_241a: 16:43 UTC, first sonar run of that day (S164F, Table 3.4; clock zero fitted to S160W depths)
rng = np.random.default_rng(20261222)
clicks = h.cs.read(Path(sys.argv[1]))


def lone(t):
    """Clicks more than 0.2 s from their neighbours, so that buzzes cannot match by chance."""
    gap = np.r_[9, np.diff(t), 9]
    return t[(gap[:-1] > .2) & (gap[1:] > .2)]


print("clicks on both lists, lone clicks only, against 100 clocks wrong by 1 to 10 min")
for world in (h.NEAR, h.FAR):
    for date, groups in world.items():
        for number, g in enumerate(groups):
            for a, b in combinations(g, 2):
                own = {}
                for t in (a, b):
                    low, high = h.cs.SPAN.get((date, number, t), (0, np.inf))
                    x = np.unique(clicks[t][0])
                    own[t] = lone(x[(x >= low) & (x <= high)]) + g[t]
                n = len(h.cs.shared(own[a], own[b]))
                wrong = np.array([len(h.cs.shared(own[a], own[b] + rng.choice([-1, 1]) * rng.uniform(60, 600))) for _ in range(100)])
                print(f"  {a}/{b[-1]:2s} {n:5d}, wrong clocks {wrong.mean():5.1f}, as many in {(wrong >= n).sum():3d} of 100")

near = {d: v for d, v in ((d, h.minutes(clicks, g, d)) for d, g in h.NEAR.items()) if v}
print("each pair on its own, all minutes")
for d, v in near.items():
    for p, (a, b) in zip(v, [q for g in h.NEAR[d] for q in combinations(g, 2)]):
        got = h.phi(p)
        null = np.array([h.phi(p, [rng.integers(len(r[1])) for r in p[0]]) for _ in range(1999)])
        print(f"  {a}/{b[-1]} {got:+.2f}, p {(1 + (null >= got).sum()) / 2000:.2f}")
print("without sw19_241, the pair exposed to sonar")
rest = {d: v for d, v in near.items() if d != "sw19_241"}
for strict in (False, True):
    got, chance, p, _ = h.score(rest, rng, 1999, strict)
    print(f"  {'away from shared clicks' if strict else 'all minutes':24s} {got:+.3f}, chance {chance:+.3f}, p {p:.4f}")
rec, s, e, clear = near["sw19_241"][0]
before = clear & (np.arange(s, e) * 60 + 30 < SONAR)
print(f"  of its {clear.sum()} minutes away from shared clicks {before.sum()} precede the first sonar run; 241a hunts in {int(rec[0][1][s - rec[0][0]:e - rec[0][0]][before].sum())} of them")
