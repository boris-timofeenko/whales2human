"""Chosen after the score: how often does a pair test with the wrong chance level link whales that never met?

strangers.py clall.txt
Pairs whales tagged on different dates of one region, dive by dive from the start of their records. Any link is false.
Chance by shuffling one whale's dives, as if their order did not matter, or by turning its day round, which keeps the order.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dive_memory as d  # noqa: E402

data = d.load(sys.argv[1])
rng = np.random.default_rng(20261222)
N, STUDIES, PAIRS = 1999, 4000, 10
tags = list(data)
north = np.array([t.startswith(d.cs.NORWAY) for t in tags])
print(f"{STUDIES} made-up studies of {PAIRS} pairs of strangers each. Share with p at most .05, one-sided; 5% is right")
for q in d.TARGETS:
    table = {}
    for i, a in enumerate(tags):
        for j, b in enumerate(tags):
            n = min(len(data[a][q]), len(data[b][q]))
            if i == j or north[i] != north[j] or n < 6:
                continue
            x, y = d.ranks(data[a][q][:n]), d.ranks(data[b][q][:n])
            turned = np.stack([np.roll(y, k) for k in range(n)])
            table[i, j] = (x @ y / n, (rng.permuted(np.tile(y, (N, 1)), axis=1) @ x) / n, (turned @ x / n)[rng.integers(n, size=N)])
    keys = list(table)
    false = np.zeros(2)
    for _ in range(STUDIES):
        used, pick = set(), []
        for k in rng.permutation(len(keys)):
            if not used & set(keys[k]):
                used |= set(keys[k])
                pick.append(table[keys[k]])
            if len(pick) == PAIRS:
                break
        real = sum(p[0] for p in pick)
        for m in (1, 2):
            false[m - 1] += (1 + (sum(p[m] for p in pick) >= real - 1e-9).sum()) / (N + 1) <= .05
    print(f"  {q:7s} shuffled {false[0] / STUDIES:.1%}, turned round {false[1] / STUDIES:.1%}   ({len(keys) // 2} possible pairs of {len({i for k in keys for i in k})} tags)")
