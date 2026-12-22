"""Does a whale's next dive resemble its last one more than its other dives of the day?

dive_memory.py clall.txt --plan   who qualifies, and power on made-up orders; never uses the true order of dives
dive_memory.py clall.txt          the score

Hunts come from ../companion-stop. Prints no click times. Rules: plan.md
"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "companion-stop"))
import companion_stop as cs  # noqa: E402

LEAST = 4               # dives a tag must give
TARGETS = ("length", "pause", "depth")


def single(clicks):
    """Tags that are the only one of their date in the table, so no companion's clicks and no pair test touched them."""
    n = Counter(t[:8] for t in clicks)
    return sorted(t for t in clicks if n[t[:8]] == 1 and len(clicks[t][0]) > 100)


def dives(t, z):
    """Whole hunts in order, without the first of the record: length, silence before it, median depth of its clicks."""
    w = cs.Whale(t, z)
    out = {k: [] for k in TARGETS}
    hunts = np.flatnonzero(w.hunt)
    for before, k in zip(hunts, hunts[1:]):
        if not w.whole[k]:
            continue
        a, b = np.searchsorted(t, [w.start[k], w.end[k]])
        out["length"].append(w.end[k] - w.start[k])
        out["pause"].append(w.start[k] - w.end[before])
        out["depth"].append(np.nanmedian(z[a:b + 1]))
    return {k: np.array(v) for k, v in out.items()}


def ranks(x):
    r = np.argsort(np.argsort(x, -1), -1).astype(float)
    r -= r.mean(-1, keepdims=True)
    return r / r.std(-1, keepdims=True)


def alike(r):
    """Mean product of neighbours' ranks: 1 if neighbours are alike, -1/(n-1) if the order is random."""
    return (r[..., 1:] * r[..., :-1]).mean(-1)


def score(series, rng, n=4999):
    """Mean over tags against every tag's own dives in random order. p is one-sided for 'neighbours alike'."""
    real = np.mean([alike(ranks(x)) for x in series])
    null = np.mean([alike(rng.permuted(np.tile(ranks(x), (n, 1)), axis=1)) for x in series], 0)
    return real, null.mean(), (1 + (null >= real - 1e-12).sum()) / (n + 1)


def verdict(p):
    return "the last dive counts more" if p <= .05 / len(TARGETS) else "not shown"


def load(path):
    clicks = cs.read(Path(path))
    d = {t: dives(*clicks[t]) for t in single(clicks)}
    return {t: v for t, v in d.items() if len(v["length"]) >= LEAST}


def main():
    data, rng = load(sys.argv[1]), np.random.default_rng(20261222)
    north = [t for t in data if t.startswith(cs.NORWAY)]
    print(f"  {len(data)} tags on {len({t[:8] for t in data})} dates, {sum(len(v['length']) for v in data.values())} dives; {len(north)} tags off Norway")
    if sys.argv[2:] == ["--plan"]:
        for rho in (0, .2, .3, .4, .6):
            hits = 0
            for _ in range(200):
                made = []
                for v in data.values():
                    e = rng.standard_normal(len(v["length"]))
                    for k in range(1, len(e)):
                        e[k] = rho * e[k - 1] + np.sqrt(1 - rho ** 2) * e[k]
                    made.append(e)
                hits += score(made, rng, 299)[2] <= .05 / len(TARGETS)
            print(f"  true likeness of neighbours {rho:.1f}: found in {hits / 200:.0%} of 200 made-up sets")
        return
    for k in TARGETS:
        real, null, p = score([v[k] for v in data.values()], rng)
        print(f"  {k:7s} neighbours {real:+.3f}, own dives in random order {null:+.3f}, p {p:.4f}  -> {verdict(p)}")


if __name__ == "__main__":
    main()
