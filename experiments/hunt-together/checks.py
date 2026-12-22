"""Chosen after the score. checks.py clall.txt"""
import sys
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hunt_together as h  # noqa: E402

warnings.filterwarnings("ignore")
clicks = h.cs.read(Path(sys.argv[1]))
rng = np.random.default_rng(20261222)


def load():
    return {d: v for d, v in ((d, h.minutes(clicks, g, d)) for d, g in h.NEAR.items()) if v}


def level(dates, lag=0, strict=True):
    """Mean over dates; each pair averaged over the second record moved lag minutes either way."""
    rows = [np.nanmean([h.phi(p, (0, k), strict) for p in v for k in {lag, -lag}]) for v in dates.values()]
    return np.nanmean(rows)


base = load()
print("stricter score throughout, minutes within 20 min of a shared click left out")
drop = {d: h.score({k: v for k, v in base.items() if k != d}, rng, 999, True)[:3] for d in base}
print(f"without any one date: {min(v[0] for v in drop.values()):+.2f} to {max(v[0] for v in drop.values()):+.2f}, largest p {max(v[2] for v in drop.values()):.3f}")
free = {d: base[d] for d in ("sw02_254", "sw19_241")}
got = h.score(free, rng, 1999, True)
print(f"only the two dates whose clocks do not come from shared clicks being found: {got[0]:+.2f}, p {got[2]:.4f}")
rest = {d: v for d, v in base.items() if d not in free}
got = h.score(rest, rng, 1999, True)
print(f"only the other seven: {got[0]:+.2f}, p {got[2]:.4f}")
for least in (3, 30):
    h.LEAST = least
    got = h.score(load(), rng, 999, True)
    print(f"{least} clicks a minute instead of 10: {got[0]:+.2f}, p {got[2]:.3f}")
h.LEAST = 10
h.AWAY = 2700
got = h.score(load(), rng, 999, True)
print(f"45 minutes around shared clicks left out instead of 20: {got[0]:+.2f}, p {got[2]:.3f}")
h.AWAY = 1200

print("is it the dives, or only long spells of hunting and rest?")
print("  one record moved by: " + ", ".join(f"{k} min {level(base, k):+.2f}" for k in (0, 5, 10, 15, 20, 30, 45, 60, 90, 120)))
close = []
for _ in range(1999):
    rows = [np.nanmean([h.phi(p, (0, rng.choice([-1, 1]) * rng.integers(15, 91)), True) for p in v]) for v in base.values()]
    close.append(np.nanmean(rows))
close = np.array(close)
print(f"  against moves of only 15 to 90 min, which keep long spells: {level(base):+.2f}, chance {close.mean():+.2f}, p {(1 + (close >= level(base)).sum()) / 2000:.4f}")
alone = [np.nanmean([p[0][k][1].mean() for p in v for k in (0, 1)]) for v in base.values()]
print(f"  minutes with hunting: {min(alone):.0%} to {max(alone):.0%} by date")
