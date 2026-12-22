"""After a comment by @tutaf on #1351: each pair's score beside the number of clicks that both tags list. pairs.py clall.txt"""
import sys
import warnings
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hunt_together as h  # noqa: E402

warnings.filterwarnings("ignore")
clicks = h.cs.read(Path(sys.argv[1]))
rows = []
for date, groups in h.NEAR.items():
    scored = iter(h.minutes(clicks, groups, date))
    for number, g in enumerate(groups):
        for a, b in combinations(g, 2):
            own = {}
            for t in (a, b):
                low, high = h.cs.SPAN.get((date, number, t), (0, np.inf))
                x = clicks[t][0]
                own[t] = x[(x >= low) & (x <= high)] + g[t]
            pair = next(scored)
            rows.append((len(h.cs.shared(own[a], own[b])), h.phi(pair), h.phi(pair, strict=True), f"{a}/{b[-1]}"))
for n, plain, strict, name in sorted(rows):
    print(f"  {name:12s} clicks on both lists {n:5d}, all minutes {plain:+.2f}, away from them {strict:+.2f}".replace("+nan", "  too few minutes"))
