"""Which pairs were really near each other? Clicks listed on both tags at the clock used, against wrong clocks.

python -I near.py clall.txt      written after review, see the page. shared() is the rule of T-1229.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shared_layer as sl  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "companion-stop"))
import companion_stop as cs  # noqa: E402

clicks = sl.cd.read(sys.argv[1], set(sl.CLOCK))
WRONG = [s * o for o in range(60, 1860, 60) for s in (1, -1)]  # 60 clocks that are 1 to 30 minutes off
for name, sets in (("TOGETHER", sl.TOGETHER), ("APART", sl.APART)):
    print(name + "        at the clock used | 60 wrong clocks: median, highest")
    for a, b in (p for pairs in sets.values() for p in pairs):
        x, y = (np.unique(clicks[t][:, 0]) + sl.CLOCK[t] for t in (a, b))
        right, wrong = len(cs.shared(x, y)), [len(cs.shared(x, y + o)) for o in WRONG]
        print("%s/%s  %5d | %4d %5d  %s" % (a, b[-1], right, np.median(wrong), max(wrong), "above every wrong clock" if right > max(wrong) else ""), flush=True)
