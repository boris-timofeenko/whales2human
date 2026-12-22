"""Planned: other limits for a buzz. limits.py clall.txt GAP RUN (seconds, gaps in a row)"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import good_hunt as g  # noqa: E402

g.FAST, g.RUN = float(sys.argv[2]), int(sys.argv[3])
tags = g.load(sys.argv[1])
got, p, dates = g.score(tags, np.random.default_rng(20261222), 1, 1999)
print(f"  {g.RUN} gaps under {g.FAST} s: {len(tags)} tags, {got:+.3f} over {dates} dates, p {p:.4f}")
