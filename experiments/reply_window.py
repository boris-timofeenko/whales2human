"""T02 #200. Freeze a return distribution at two seconds after the recipient."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.spatial.distance import cdist

from .early_entry import DAYS, GREEDY, BIRTH, MS, S, read

DEV = tuple(DAYS.values())
TRANSFER = ("20160412", "20180520", "20180523")
NAMES = "history full peak dip Bclock onset rotated"


@dataclass
class Case:
    file: str
    b: int
    a: int
    next_b: int
    y: int
    age: float
    onset: float
    own: float
    later: bool
    features: list
    lag: float


def cases(rec, calls, disputed, count):
    marked = sorted((t, i) for i, (_, ts) in calls.items() for t in ts)
    bad = set(disputed)
    for i, (_, ts) in calls.items():
        lo = bisect_left(marked, (ts[0]-2*MS,))
        hi = bisect_right(marked, (ts[0]+2*MS, float("inf")))
        if any(k != i for _, k in marked[lo:hi]):
            bad.add(i)
    b = sorted((ts[0], i) for i, (role, ts) in calls.items() if role)
    a = sorted((ts[0], i) for i, (role, ts) in calls.items() if not role)
    count.update(files=1, rows=len(calls), anchors=len(b))
    for k, (t, j) in enumerate(b):
        now = t+2*S
        lo = bisect_left(b, (t-8*S,))
        h = bisect_right(a, (now, float("inf")))
        if lo == k:
            count["no prior"] += 1
        elif any(i in bad for _, i in b[lo:k+1]):
            count["bad history"] += 1
        elif k+1 == len(b) or b[k+1][0] > t+6*S:
            count["no return in range"] += 1
        elif b[k+1][0] <= now:
            count["already"] += 1
        elif b[k+1][1] in bad:
            count["bad return"] += 1
        elif not h:
            count["no A"] += 1
        elif a[h-1][1] in bad:
            count["bad A"] += 1
        else:
            start, i = a[h-1]
            past = [v for v in calls[i][1] if v <= now]
            age = (now-past[-1])/S
            if len(past) < 2:
                count["short A"] += 1
                continue
            if not .25 <= age <= 3.5:
                count["A age"] += 1
                continue
            bp = [v for v in calls[j][1] if v <= now]
            prior = sum(t-8*S <= v < t and z not in bad for v, z in a[:h])
            since = sum(t <= v and z not in bad for v, z in a[:h])
            x = [(t-b[k-1][0])/(1.5*S), (bp[-1]-t)/(.5*S), len(bp)/3,
                 prior/2, (k-lo)/2, since, (now-start)/S]
            y = (b[k+1][0]-now-1)//(S//4)
            assert 0 <= y < 16
            count["scored"] += 1
            yield Case(rec, j, i, b[k+1][1], y, age, (now-start)/S,
                       (now-bp[-1])/S, len(past) < len(calls[i][1]), x, (b[k+1][0]-now)/S)


def distribution(train, test, pseudo=.5):
    dist = cdist([r.features for r in test], [r.features for r in train], "sqeuclidean")
    freq = pseudo+np.exp(-.5*dist)@np.eye(16)[[r.y for r in train]]
    return freq/freq.sum(axis=1, keepdims=True)


def profile(age, peak=True, dip=True):
    """Average of the fixed weights inside each quarter-second cell."""
    left = np.asarray(age)[:, None]+np.arange(16)/4

    def inside(a, b):
        return 4*np.maximum(0, np.minimum(left+.25, b)-np.maximum(left, a))

    return 1+.432*peak*inside(2.5, 3.5)-.414*dip*inside(.25, 2)


def score(train, rows):
    p = distribution(train, rows)
    y = np.array([r.y for r in rows])
    age = np.array([r.age for r in rows])
    def cost(q):
        return -np.log2(q[np.arange(len(y)), y]/q.sum(axis=1))

    full = profile(age)
    losses = [cost(p), cost(p*full), cost(p*profile(age, dip=False)),
              cost(p*profile(age, peak=False)), cost(p*profile([r.own for r in rows])),
              cost(p*profile([r.onset-1 for r in rows]))]
    rotated = rotate_loss(p, full, rows, y)
    return np.column_stack(losses+[rotated])


def rotate_loss(p, full, rows, y):
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        groups[r.file].append(i)

    rotated = -np.log2((p*full)[np.arange(len(y)), y]/(p*full).sum(axis=1))
    for idx in groups.values():
        if len(idx) == 1:
            continue
        # Over all nonzero shifts each other age occurs once at this index.
        for j in idx:
            use = [k for k in idx if k != j]
            q = full[use]*p[j]
            rotated[j] = -np.log2(q[:, y[j]]/q.sum(axis=1)).mean()
    return rotated


def challenge(days, data):
    print("diagnostic day active wins losses history dip fixed B onset rotated",
          "fixed+A B+A light-history light-full light-dip")
    scores = []
    windows = []
    doubles = []
    for day in days:
        rows = data[day]
        if not rows:
            continue
        train = [r for d in DEV if d != day for r in data[d]]
        p = distribution(train, rows)
        light = distribution(train, rows, .05)
        age = np.array([r.age for r in rows])
        y = np.array([r.y for r in rows])
        at = np.arange(len(y))

        def cost(q):
            return -np.log2(q[at, y]/q.sum(axis=1))

        dip = profile(age, peak=False)
        peak = profile(age, dip=False)
        fixed = profile(np.ones(len(y)), peak=False)
        own = profile([r.own for r in rows], peak=False)
        onset = profile([r.onset-1 for r in rows], peak=False)
        rotated = rotate_loss(p, dip, rows, y)
        loss = np.column_stack([cost(p), cost(p*dip), cost(p*fixed), cost(p*own),
                                cost(p*onset), rotated, cost(p*fixed*dip), cost(p*own*dip),
                                cost(light), cost(light*profile(age)), cost(light*dip)])
        gains = loss[:, 0]-loss[:, 1]
        scores.append(loss.mean(axis=0))
        double = np.column_stack([cost(p*own), cost(p*own*dip), cost(p*own**2),
                                  cost(p*own*fixed), cost(p*own*onset),
                                  rotate_loss(p*own, dip, rows, y),
                                  cost(light*own), cost(light*own*dip)])
        doubles.append(double.mean(axis=0))
        print("double", day, *doubles[-1].round(6))
        print("dip", day, sum(age < 2), sum(gains > 1e-10), sum(gains < -1e-10),
              *scores[-1].round(6))
        offset = np.array([r.lag+r.age for r in rows])
        windows.append([sum((offset >= .25) & (offset < 2)), np.sum(p*(1-dip)/.414),
                        sum((offset >= 2.5) & (offset < 3.5)), np.sum(p*(peak-1)/.432)])
        print("windows", day, *np.round(windows[-1], 4))
    print("challenge", days[0], *np.mean(scores, axis=0).round(6))
    print("double mean", days[0], *np.mean(doubles, axis=0).round(6))
    print("counts dip peak", days[0], *np.sum(windows, axis=0).round(4))


def report(days, data, details):
    out = defaultdict(list)
    for day in days:
        rows = data[day]
        if not rows:
            print("no cases", day)
            continue
        train = [r for d in DEV if d != day for r in data[d]]
        loss = score(train, rows)
        gains = loss[:, 0]-loss[:, 1]
        print(day, len(rows), len({(r.file, r.a) for r in rows}), len({r.file for r in rows}),
              sum(gains > 1e-10), *loss.mean(axis=0).round(6), "gain", round(gains.mean(), 6))
        if details:
            for r, line in zip(rows, loss):
                print("case", day, r.file, r.b, r.a, r.next_b, r.y+1, r.age,
                      int(r.later), *line.round(7))
        for key, use in [("all", [True]*len(rows)), ("ended", [not r.later for r in rows]),
                         ("older", [r.age >= .5 for r in rows])]:
            if any(use):
                out[key].append((sum(use), loss[use].mean(axis=0)))
                if key != "all":
                    print(day, key, sum(use), round(gains[use].mean(), 6))
    for key, stats in out.items():
        mean = np.array([v for _, v in stats])
        print("panel", days[0], key, len(stats), sum(n for n, _ in stats),
              *mean.mean(axis=0).round(6))
        if key == "all" and len(stats) > 1:
            gains = mean[:, 0]-mean[:, 1]
            leave = (gains.sum()-gains)/(len(gains)-1)
            print("leave day", round(leave.min(), 6), round(leave.max(), 6))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    recordings, disputed = read(args.root)
    data, counts = defaultdict(list), defaultdict(Counter)
    for (day, rec), calls in sorted(recordings.items()):
        flags = disputed if day in DEV else set()
        data[day].extend(cases(rec, calls, flags, counts[day]))
    for day, cnt in counts.items():
        print("filter", day, dict(cnt))
    print("day n A files wins", NAMES)
    for days in (DEV, TRANSFER, [BIRTH], [GREEDY]):
        report(days, data, args.details)
        challenge(days, data)
        top = Counter((d, r.file) for d in days for r in data[d]).most_common(1)
        if top:
            (d, rec), size = top[0]
            print("drop largest and refit", d, rec, size)
            trimmed = dict(data)
            trimmed[d] = [r for r in data[d] if r.file != rec]
            report(days, trimmed, False)


if __name__ == "__main__":
    main()
