"""Usage: python3 -I experiments/called_off_dives.py DATA_DIR

The gate of called-off-dives-plan.md: are there enough dives that were called off, and enough descents during which another
whale's coda was heard? DATA_DIR holds S06/*.mat (depth of the Dominica tags) and S19A/*.csv (codas). It prints counts by
tag and never whether the dives with a coda are the ones that were called off.
"""

import argparse
import csv
from pathlib import Path

import numpy as np
from scipy.io import loadmat

SURFACE, BEGUN, DEEP, TURN = (
    10,
    30,
    300,
    150,
)  # m: top layer; a descent has begun; a hunting dive; called off before this
JUMP = 5  # m/s
SLOWEST = 5  # percent of the hunting dives that start more slowly than the limit


def descents(p, fs):
    """Every excursion from the top layer past BEGUN: when it left SURFACE, passed BEGUN and passed TURN or turned (s),
    and its greatest depth."""
    out, down = [], p > SURFACE
    edges = np.flatnonzero(np.diff(down.astype(int)))
    start = edges[~down[edges]] + 1
    for a in start:
        back = np.argmax(~down[a:])
        part = p[a : a + back] if back else p[a:]
        if not back or part.max() <= BEGUN:  # the record ends below the surface, or the whale stayed shallow
            continue
        if np.argmax(part > BEGUN) < fs * (BEGUN - SURFACE) / JUMP:  # no whale is that fast: a jump of the sensor
            continue
        far = np.argmax(part > TURN) if part.max() > TURN else part.argmax()
        out.append((a / fs, (a + np.argmax(part > BEGUN)) / fs, (a + far) / fs, part.max()))
    return np.array(out).reshape(-1, 4)


def heard(path):
    """Starts of the codas of other whales by tag, in seconds of the tag's clock."""
    out = {}
    with path.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["Focal"] and int(float(r["Focal"])) == 0:  # some rows name no caller
                out.setdefault(r["REC"][2:6], []).append(float(r["TsTo"]))
    return {k: np.sort(v) for k, v in out.items()}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path)
    data = ap.parse_args().data
    codas, tags = heard(next((data / "S19A").glob("*.csv"))), {}
    for f in sorted((data / "S06").glob("sw*prh*.mat")):
        m = loadmat(f, variable_names=["p", "fs"])
        tags[f.name[5:9]] = descents(np.nan_to_num(m["p"].ravel().astype(float)), float(m["fs"].ravel()[0]))
    speed = {k: (BEGUN - SURFACE) / (d[:, 1] - d[:, 0]) for k, d in tags.items()}
    limit = np.percentile(np.concatenate([speed[k][d[:, 3] > DEEP] for k, d in tags.items()]), SLOWEST)
    print(
        f"{len(tags)} tags; hunting dives go from {SURFACE} to {BEGUN} m at {limit:.2f} m/s or more in {100 - SLOWEST}% of cases"
    )
    print(
        "tag: descents past 30 m; started as fast as a hunting dive; of those called off before 150 m; with another whale's coda on the way down"
    )
    every = np.zeros(4, int)
    for k, d in tags.items():
        fast = speed[k] >= limit
        x = codas.get(k, np.zeros(0))
        with_coda = np.searchsorted(x, d[:, 2]) > np.searchsorted(x, d[:, 0])
        row = np.array([len(d), fast.sum(), (fast & (d[:, 3] < TURN)).sum(), (fast & with_coda).sum()])
        every += row
        print(f"  {k}: {row[0]}; {row[1]}; {row[2]}; {row[3]}" + ("" if len(x) else " (no codas of others marked)"))
    whales = sum(((speed[k] >= limit) & (d[:, 3] < TURN)).any() for k, d in tags.items())
    print(f"all: {every[0]}; {every[1]}; {every[2]} on {whales} tags; {every[3]}")
    print(
        f"the plan needs 20 dives called off on five tags, and 10 descents with a coda: {'go on' if every[2] >= 20 and whales >= 5 and every[3] >= 10 else 'STOP, no score'}"
    )
    print("== Counted afterwards, asked for in review: the slow starts that the gate leaves out")
    slow, turned = [], []
    for k, d in tags.items():
        x = codas.get(k, np.zeros(0))
        for v, (left, _, far, deep) in zip(speed[k], d, strict=True):
            if v < limit:
                coda = np.searchsorted(x, far) > np.searchsorted(x, left)
                slow.append((deep < TURN, coda, len(x) > 0))
                if deep < TURN:
                    turned.append(k)
                    print(
                        f"  {k}: left 10 m at {left:.0f} s, {v:.2f} m/s, turned at {deep:.0f} m"
                        + (", another whale's coda on the way" if coda else "")
                    )
    back, coda, marked = np.array(slow).T
    print(f"  {len(back)} slow starts, {back.sum()} turned back before {TURN} m, on {len(set(turned))} tags")
    print(
        f"  on tags with codas of others marked, {marked.sum()}: with such a coda on the way {coda.sum()}, turned back {(back & coda).sum()}; without {(marked & ~coda).sum()}, turned back {(back & marked & ~coda).sum()}"
    )
    print(f"  fast and slow together: {every[0]} descents, {every[2] + back.sum()} turned back; the plan needs 20")


if __name__ == "__main__":
    main()
