"""Usage: python3 -I experiments/neighbour_stops.py [--gate]

When one whale stops hunting, do its neighbours stop too? Implements neighbour-stops-plan.md on the tracks of T-1171
(beat-pace-trains.txt). --gate prints how well a direction can be foretold and how many clear stops there are. It prints
no time of a stop and nothing about two stops together.
"""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import beat_trains as bt

BIN, WAIT, FOLLOWED, FIT = 10, 30, 30, 12  # s; bins that must stay silent, that a whale was followed, for the trend
APART, OTHERS = 0.5, 2  # ms between two directions; other whales that must be heard meanwhile
STEPS = (6, 12, 18, 24, 30)  # bins ahead at which the forecast of a direction is checked


class Track:
    def __init__(self, x):
        self.bins = np.array(sorted(x.way))
        self.way = np.array([x.way[b] for b in self.bins])
        self.first, self.last = int(self.bins[0]), int(self.bins[-1])

    def at(self, b):
        """Direction in a bin inside the track, by interpolation."""
        return float(np.interp(b, self.bins, self.way))


def trend(bins, way):
    """Straight line through the last two minutes: direction at the last bin, and change per bin."""
    k = bins > bins[-1] - FIT
    if k.sum() < 3:
        return float(way[-1]), 0.0
    v, d = np.polyfit(bins[k] - bins[-1], way[k], 1)
    return float(d), float(v)


def misses(tracks):
    """How far a direction is from its forecast, inside long tracks, one point every two minutes."""
    out = {h: [] for h in STEPS}
    for x in tracks:
        for b in range(x.first + FIT, x.last - min(STEPS), FIT):
            k = x.bins <= b
            d, v = trend(x.bins[k], x.way[k])
            for h in STEPS:
                if b + h <= x.last:
                    out[h].append(abs(x.at(b + h) - d - v * (x.bins[k][-1] * -1 + b + h)))
    return out


def gate(days):
    every = {h: [] for h in STEPS}
    for date, tracks in days.items():
        m = misses(tracks)
        for h in STEPS:
            every[h] += m[h]
        spans = np.array([x.last - x.first + 1 for x in tracks]) / 6
        print(
            f"{date}: {len(tracks)} tracks, {(spans >= 5).sum()} of at least five minutes, longest {spans.max():.0f} min; directions from {min(x.way.min() for x in tracks):.1f} to {max(x.way.max() for x in tracks):.1f} ms"
        )
        print(
            "  miss of the forecast direction after 1, 2, 3, 4, 5 min, ms, median and 90%: "
            + "; ".join(
                f"{np.median(m[h]):.2f} {np.percentile(m[h], 90):.2f} (n {len(m[h])})" if m[h] else "-" for h in STEPS
            )
        )
    miss = [np.percentile(every[h], 90) for h in STEPS[:4]] + [max(every[STEPS[4]] or [np.percentile(every[24], 90)])]
    total = 0
    for date, tracks in days.items():
        chains = whales(tracks)
        long, inside, silent = clear(tracks, chains, miss)
        strict = clear(tracks, chains, [APART] * 5)[2]
        total += silent
        print(
            f"{date}: {len(chains)} joined tracks, {long} followed for five minutes, {inside} of them end in time; clear stops {silent}, or {strict} if a direction could be foretold to within {APART} ms"
        )
    print(f"clear stops in all: {total}; the plan needs 30")
    print(
        "seconds between the starts of two tracks, on average: "
        + ", ".join(
            f"{date} {BIN * (max(x.first for x in v) - min(x.first for x in v)) / (len(v) - 1):.1f}"
            for date, v in days.items()
        )
    )
    return every


def whales(tracks):
    """Tracks joined into whales: the next track may start up to 30 s after the last one ended, at most 1 ms off its
    forecast direction, and each must be the other's best choice."""
    ends = [(x.last, *trend(x.bins, x.way)) for x in tracks]
    best, back = {}, {}
    for i, (b, d, v) in enumerate(ends):
        for j, y in enumerate(tracks):
            h = y.first - b
            if j != i and 0 < h <= 3 and (miss := abs(y.way[0] - d - v * h)) <= 1:
                if miss < best.get(i, (9, 0))[0]:
                    best[i] = (miss, j)
                if miss < back.get(j, (9, 0))[0]:
                    back[j] = (miss, i)
    follow = {i: j for i, (_, j) in best.items() if back[j][1] == i}
    chains = []
    for i in range(len(tracks)):
        if i not in follow.values():
            chain = [i]
            while chain[-1] in follow:
                chain.append(follow[chain[-1]])
            chains.append(chain)
    return chains


def clear(tracks, chains, miss):
    """Whales followed for five minutes, those of them that end five minutes before the recording does, and those after
    which no track starts near the forecast direction for five minutes, within the 90% miss, while others are heard."""
    stop, long, inside, silent = max(x.last for x in tracks), 0, 0, 0
    for c in chains:
        x = tracks[c[-1]]
        if x.last - tracks[c[0]].first + 1 < FOLLOWED:
            continue
        long += 1
        if x.last + WAIT > stop:
            continue
        inside += 1
        d, v = trend(x.bins, x.way)
        near = [
            y
            for y in tracks
            if 0 < (h := y.first - x.last) <= WAIT
            and abs(y.way[0] - d - v * h) <= max(APART, np.interp(h, STEPS, miss))
        ]
        heard = sum(y.first <= x.last + WAIT and y.last >= x.last + WAIT // 2 for y in tracks)
        silent += not near and heard >= OTHERS
    return long, inside, silent


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gate", action="store_true")
    ap.parse_args()
    gate({date: [Track(x) for x in tracks if x.way] for date, tracks in bt.read().items()})


if __name__ == "__main__":
    main()
