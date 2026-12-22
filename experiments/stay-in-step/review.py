"""After review of #1357: how many common rests there are, and the score without them and without the sonar pair. review.py clall.txt"""
import sys
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stay_in_step as s  # noqa: E402

warnings.filterwarnings("ignore")
h = s.h
rng = np.random.default_rng(20261222)
clicks = h.cs.read(Path(sys.argv[1]))
dates = {d: v for d, v in ((d, h.minutes(clicks, g, d)) for d, g in h.NEAR.items()) if v}


def rest_ends(start, x):
    first, c = s.cycles(x)
    t, out = start + first, []
    for hunt, pause in c[:-1]:
        t += len(hunt) + pause
        if pause > s.REST:
            out.append(t)
    return out


common = {}
for d, pairs in dates.items():
    ends = sorted((x + y) / 2 for p in pairs for x in rest_ends(*p[0][0]) for y in rest_ends(*p[0][1]) if abs(x - y) <= 5)
    if ends:
        common[d] = 1 + int((np.diff(ends) > 10).sum())        # one event may show in several pairs of a trio
print(f"both whales end a rest over {s.REST} min within 5 min of each other: {sum(common.values())} times, " + ", ".join(f"{d} {n}" for d, n in common.items()))
for name, use in (("all dates", dates), ("without sw19_241, exposed to sonar", {d: v for d, v in dates.items() if d != "sw19_241"}),
                  ("without the dates with a common rest", {d: v for d, v in dates.items() if d not in common})):
    for rests in (False, True):
        got, chance, p, _ = s.score(use, rng, 1999, rests)
        print(f"  {name:38s} {'starts after rests kept' if rests else 'first start kept':24s} {got:+.3f}, own cycles in another order {chance:+.3f}, p {p:.4f}, {len(use)} dates")
