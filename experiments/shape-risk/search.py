"""Optional replay of the search stages. Only the first 42 enter the hindsight bound."""

import csv
import sys
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from calls import Catalog, dayweights, panel_index
from features import Design, rotated_loss
from models import Learner
from variants import Variants


def bounds(z, forecasts):
    """The two stages below use outcomes for certification only."""
    # Same 16-significant-digit probability convention as in the local search.
    inputs = {
        k[2:]: [Q(format(x, ".16g")) for x in q] for k, q in forecasts.items() if k.startswith("1.")
    }
    assert len(inputs) == 42
    assert all(min(u) >= 0 and max(u) <= 1 for u in inputs.values())
    sizes = Counter(z["day"])

    def verify(at, mix):
        assert sum(at.values()) == sum(mix.values()) == 1
        assert min(at.values()) >= 0 and min(mix.values()) >= 0
        gains = dict.fromkeys(sizes, Q(0))
        t = dict.fromkeys(inputs, Q(0))
        for j, day in enumerate(z["day"]):
            p = inputs["base"][j]
            y = int(z["y"][j])
            q = sum(v * inputs[k][j] for k, v in mix.items())
            g = (y - p) ** 2 - (y - q) ** 2
            gains[day] += g / sizes[day]
            for k, column in inputs.items():
                t[k] += at.get(day, 0) * (g + 2 * (y - q) * (column[j] - q)) / sizes[day]
        assert sum(mix[k] * t[k] for k in mix) == sum(at[d] * gains[d] for d in at)
        lo = min(gains.values())
        hi = max(t.values())
        assert lo <= hi < Q(1, 200)
        print("Worst date bracket", float(lo), float(hi), file=sys.stderr)
        return lo, hi

    # A short certificate, then a tighter one. The optimizer is not needed to verify either.
    verify(
        {"2015-04-07": Q(3, 5), "2016-05-12": Q(2, 5)}, {"peer_step": Q(9, 10), "cal_B": Q(1, 10)}
    )
    lo, hi = verify(
        {
            "2015-04-07": Q(592047418919, 1000000000066),
            "2016-04-24": Q(6314905135, 1000000000066),
            "2016-05-12": Q(401637676012, 1000000000066),
        },
        {
            "peer_step": Q(855490078218, 10**12),
            "abs_H": Q(14422318563, 10**12),
            "rel_3": Q(86354252058, 10**12),
            "cal_B": Q(43733351161, 10**12),
        },
    )
    assert hi - lo < Q(1, 10**7)


def replay(path):
    c = Catalog(path)
    design = Design(c)
    learner = Learner(design)
    stages = Variants(learner, path)
    evaluate = stages.add(c.D)
    main = design.apply(c.D, c.main)
    f = evaluate(main)
    assert len(f) == 82
    bounds(main, f)
    print("Learned mixture", learner.fit(c.D)[1]["weights"]["stack"], file=sys.stderr)
    shifted = rotated_loss(c, main, evaluate)
    one = rotated_loss(c, main, evaluate, one=True)
    held = []
    for day in c.D:
        dates = tuple(d for d in c.D if d != day)
        rows = design.held(dates, day)
        held.append((rows, stages.add(dates)(rows)))
    other = []
    for tags in ("abb", "bab", "aab"):
        rows = design.apply(c.D, panel_index(c, tags))
        other.append((rows, evaluate(rows)))
    w = dayweights(main["day"])
    use = c.clear[c.main]
    wc = dayweights(main["day"][use])
    days = sorted(set(main["day"]))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        [
            "rule",
            "early",
            "loss",
            "gain",
            "wins",
            "at_target",
            "min",
            "omit_low",
            "rotations",
            "one_shift",
            "clear",
            *days,
            "abb",
            "bab",
            "aab",
        ]
    )

    def gain(z, v):
        return (z["p"] - z["y"]) ** 2 - (v - z["y"]) ** 2

    for key, q in f.items():
        early = np.mean([gain(z, pred[key]).mean() for z, pred in held])
        loss = w @ (q - main["y"]) ** 2
        g = gain(main, q)
        per_day = np.array([g[main["day"] == d].mean() for d in days])
        omit = (per_day.sum() - per_day) / (len(days) - 1)
        alt = [dayweights(z["day"]) @ gain(z, pred[key]) for z, pred in other]
        row = [
            early,
            loss,
            w @ g,
            sum(per_day > 1e-12),
            sum(per_day >= 0.005),
            min(per_day),
            min(omit),
            w @ shifted[key] - loss,
            w @ one[key] - loss,
            wc @ g[use],
            *per_day,
            *alt,
        ]
        writer.writerow([key, *[format(v, ".12f") for v in row]])
    # Change the held answers while keeping all prefixes and the fitted parameters fixed.
    altered = dict(main, y=1 - main["y"])
    again = evaluate(altered)
    for k, v in f.items():
        np.testing.assert_array_equal(v, again[k])
    print("PASS: 42 initial forecasts, 19 stress checks and 21 final comparisons", file=sys.stderr)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Keep assertions enabled")
    replay(Path(sys.argv[1]))
