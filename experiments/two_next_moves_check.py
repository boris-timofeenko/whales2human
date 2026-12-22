"""Usage: python3 -I experiments/two_next_moves_check.py DATA_DIR experiments/beat-pace-trains.txt

Independent recount of both gates of T-1398, written from the two plans by a separate agent (OpenAI GPT-6.2) that did not
read called_off_dives.py or neighbour_stops.py.
"""

import argparse
import bisect
import csv
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import linear_regression

import numpy as np
from scipy.io import loadmat


def dive_gate(root):
    dives = []
    jumps = 0
    files = sorted((root / "S06").glob("sw*prh*.mat"))
    assert len(files) == 27
    for path in files:
        tag = path.stem.split("_")[1][:4]
        mat = loadmat(path, variable_names=["p", "fs"], squeeze_me=True)
        depth = mat["p"]
        fs = float(mat["fs"])
        assert depth.ndim == 1 and fs > 0
        below = np.isfinite(depth) & (depth > 10)
        edges = np.flatnonzero(np.diff(below, prepend=False, append=False))
        for start, end in edges.reshape(-1, 2):
            if start == 0 or not np.isfinite(depth[start - 1]):
                continue
            excursion = depth[start:end]
            at_30 = np.flatnonzero(excursion >= 30)
            if not len(at_30):
                continue
            elapsed = at_30[0] / fs
            if elapsed < 4:
                jumps += 1
                continue
            peak = int(excursion.argmax())
            max_depth = excursion[peak]
            through_150 = max_depth >= 150
            returned = end < len(depth) and np.isfinite(depth[end]) and depth[end] <= 10
            called_off = returned and not through_150
            if through_150:
                cutoff = np.argmax(excursion >= 150)
            else:
                cutoff = peak
            dives.append((tag, 20 / elapsed, max_depth, returned, called_off, start / fs, (start + cutoff) / fs))
    hunting = [d[1] for d in dives if d[2] > 300]
    limit = float(np.quantile(hunting, 0.05))
    fast = [d for d in dives if d[1] >= limit]
    aborted = [d for d in fast if d[4]]
    tags = {d[0] for d in aborted}
    codas, wearers = defaultdict(list), defaultdict(set)
    with (root / "S19A/dswp-2014-2016-retagged-maor-2025.csv").open(newline="") as f:
        for row in csv.DictReader(f):
            tag = row["REC"][2:6]
            flag = row["Focal"].strip()
            if flag in ("0", "0.0"):
                codas[tag].append(float(row["TsTo"]))
            if flag in ("1", "1.0") and row["IDN"].strip():
                wearers[tag].add(float(row["IDN"]))
    for times in codas.values():
        times.sort()
    exposed = []
    for d in fast:
        times = codas.get(d[0], [])
        i = bisect.bisect_right(times, d[5])
        if i < len(times) and times[i] < d[6]:
            exposed.append(d)
    print(
        f"Dives: {len(dives)} descents, {jumps} jumps dropped, {len(hunting)} >300 m; "
        f"limit {limit:.9f} m/s ({20 / limit:.9f} s); {len(fast)} fast "
        f"({sum(d[1] == limit for d in fast)} ties), {len(aborted)} aborted on {len(tags)} tags, "
        f"{len(exposed)} with coda, {sum(d[4] for d in exposed)} both."
    )
    named = {next(iter(wearers[t])) for t in tags if len(wearers[t]) == 1}
    print(
        f"Diagnostics: {len(named)} distinct unambiguous wearer IDs from {sum(len(wearers[t]) == 1 for t in tags)} "
        f"of {len(tags)} abort tags; {sum(not d[3] and d[2] < 150 for d in fast)} fast censored before 150 m, "
        f"{sum(d[0] not in codas for d in fast)} fast on tags without nonwearer codas."
    )


@dataclass
class Track:
    number: int
    onset: int
    end: int
    bins: dict[int, float]

    @property
    def first(self):
        return next(iter(self.bins))

    @property
    def last(self):
        return next(reversed(self.bins))

    def line(self, at):
        points = [(b - at, self.bins[b]) for b in range(at - 12, at + 1) if b in self.bins]
        if len(points) == 1:
            return 0.0, points[0][1]
        return linear_regression(*zip(*points))


def read_tracks(source):
    groups = defaultdict(list)
    with source.open() as f:
        for line in f:
            left, right = line.split("|")
            date, number, onset, *gaps = left.split()
            start, *values = right.split()
            onset = int(onset)
            end = onset + sum(map(int, gaps))
            bins = {b: int(value) * 0.00005 for b, value in enumerate(values, int(start)) if value != "-"}
            track = Track(int(number), onset, end, bins)
            assert (track.first, track.last) == (onset // 1_000_000, end // 1_000_000)
            groups[date].append(track)
    return groups


def stop_gate(source):
    for date, tracks in sorted(read_tracks(source).items()):
        tracks.sort(key=lambda t: (t.onset, t.number))
        onsets = [t.onset for t in tracks]
        long = [t for t in tracks if t.last - t.first >= 30]
        # Every eligible 10 s anchor, counting an observed target once per anchor and horizon.
        misses = [[] for _ in range(31)]
        for t in long:
            for b in t.bins:
                if b - t.first < 12 or b + 1 > t.last:
                    continue
                if sum(k in t.bins for k in range(b - 12, b + 1)) < 2:
                    continue
                slope, intercept = t.line(b)
                for h in range(min(30, t.last - b) + 1):
                    if (y := t.bins.get(b + h)) is not None:
                        misses[h].append(abs(y - (intercept + slope * h)))
        median, p90 = np.quantile(misses[6], [0.5, 0.9])
        radii = [max(0.5, float(np.quantile(m, 0.9))) if m else None for m in misses]
        forward, backward = {}, {}
        fit = [t.line(t.last) for t in tracks]
        for i, t in enumerate(tracks):
            slope, intercept = fit[i]
            lo = bisect.bisect_right(onsets, t.end)
            hi = bisect.bisect_right(onsets, t.end + 3_000_000)
            for j in range(lo, hi):
                u = tracks[j]
                miss = abs(u.bins[u.first] - (intercept + slope * (u.first - t.last)))
                if miss <= 1:
                    gap = u.onset - t.end
                    forward[i] = min((miss, gap, j), forward.get(i, (np.inf, 0, 0)))
                    backward[j] = min((miss, gap, i), backward.get(j, (np.inf, 0, 0)))
        following = {i: j for i, (_, _, j) in forward.items() if backward[j][2] == i}
        roots = set(following.values())
        chains = []
        for i, t in enumerate(tracks):
            if i in roots:
                continue
            bins = dict(t.bins)
            onset = t.onset
            while i in following:
                i = following[i]
                bins.update(tracks[i].bins)
            chains.append(Track(i, onset, tracks[i].end, bins))
        end_of_date = max(t.end for t in tracks)
        clear = 0
        beyond_effort = 0
        uncalibrated = 0
        for t in chains:
            if t.last - t.first < 30:
                continue
            midway = t.end + 15_000_000
            horizon = t.end + 30_000_000
            others = [u for u in chains if u.number != t.number and u.onset <= midway <= u.end]
            if len(others) < 2:
                continue
            slope, intercept = t.line(t.last)
            lo = bisect.bisect_right(onsets, t.end)
            hi = bisect.bisect_right(onsets, horizon)
            plausible = False
            unknown = False
            for u in tracks[lo:hi]:
                h = u.first - t.last
                if radii[h] is None:
                    unknown = True
                    continue
                if abs(u.bins[u.first] - (intercept + slope * h)) <= radii[h]:
                    plausible = True
                    break
            if plausible:
                continue
            if horizon > end_of_date:
                beyond_effort += 1
            elif unknown:
                uncalibrated += 1
            else:
                clear += 1
        print(
            f"{date}: {len(tracks)} tracks, {len(long)} long, {len(misses[6])} 60-s forecasts, "
            f"absolute miss median {median:.4f} ms, p90 {p90:.4f} ms; {clear} clear stops; "
            f"{len(following)} joins, {sum(t.last - t.first >= 30 for t in chains)} long joined chains, "
            f"{beyond_effort} otherwise clear past end of date, {uncalibrated} uncalibrated."
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path, help="Folder containing S06 and S19A")
    parser.add_argument("tracks", type=Path, help="Direction-track text file")
    args = parser.parse_args()
    dive_gate(args.data)
    stop_gate(args.tracks)
