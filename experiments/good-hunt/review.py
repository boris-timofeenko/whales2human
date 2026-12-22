"""After review of #1387 by @yesetsissenov: two choices that the plan did not state. review.py clall.txt"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import good_hunt as g  # noqa: E402

rng = np.random.default_rng(20261222)
clicks, tags = g.cs.read(Path(sys.argv[1])), g.load(sys.argv[1])
for whole in (False, True):
    for every in (False, True):
        world = {}
        for tag, (rate, depth) in tags.items():
            if every:
                t, z = clicks[tag]
                w = g.cs.Whale(t, z)
                depth = np.array([np.nanmedian(z[(t >= w.start[k]) & (t <= w.end[k])]) for k in np.flatnonzero(w.hunt)])
            keep = np.isfinite(rate) if whole else np.ones(len(rate), bool)
            world[tag] = rate[keep], depth[keep]
        got, p, _ = g.score(world, rng)
        print(f"  neighbours {'whole hunts only' if whole else 'also cut short':17s} depth of {'all clicks' if every else 'usual clicks':13s} {got:+.3f}, one-sided p {p:.4f}, two-sided {2 * min(p, 1 - p):.3f}")
