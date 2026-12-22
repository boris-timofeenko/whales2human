"""Chosen after the score. checks.py clall.txt"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stay_in_step as s  # noqa: E402

h = s.h
clicks = h.cs.read(Path(sys.argv[1]))
rng = np.random.default_rng(20261222)
base = {d: v for d, v in ((d, h.minutes(clicks, g, d)) for d, g in h.NEAR.items()) if v}
print("starts after rests kept, p for the correlation against the whales' own cycles in another order")
for rest in (15, 20, 40, 60):
    s.REST = rest
    g, c, p, _ = s.score(base, rng, 999, True)
    print(f"  a rest is a pause over {rest} min: {g:+.2f} vs {c:+.2f}, p {p:.3f}")
s.REST = 25
drop = {d: s.score({k: v for k, v in base.items() if k != d}, rng, 499, True) for d in base}
print("  without one date: p " + ", ".join(f"{d[2:]} {v[2]:.3f}" for d, v in drop.items()))
whole = {d: [(r, a, b, np.ones_like(k)) for r, a, b, k in v] for d, v in base.items()}
g, c, p, _ = s.score(whole, rng, 999, True)
print(f"  all minutes, also beside shared clicks: {g:+.2f} vs {c:+.2f}, p {p:.3f}")
long = {}
for d, v in base.items():
    long[d] = [(r, a, b, k & (np.arange(a, b) >= a + 120)) for r, a, b, k in v]
g, c, p, _ = s.score(long, rng, 999, True)
print(f"  without the first two common hours: {g:+.2f} vs {c:+.2f}, p {p:.3f}")
