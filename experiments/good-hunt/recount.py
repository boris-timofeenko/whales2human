"""Second count with plain loops and no shared code. The same agent wrote both. recount.py clall.txt"""
import random
import sys
from statistics import mean, median

rows = {}
with open(sys.argv[1]) as f:
    next(f)
    for line in f:
        _, s, tag, z = line.split()
        rows.setdefault(tag.strip('"'), {}).setdefault(float(s), None if z == "NA" else float(z))
found = {}
for tag, r in rows.items():
    if tag == "sw19_248b" or len(r) < 100:
        continue
    t = sorted(r)
    starts, run, last_end = [], [t[0]], -9e9
    for a, b in zip(t, t[1:] + [9e9]):
        if b - a < .1:
            run.append(b)
            continue
        if len(run) >= 11:
            if run[0] - last_end > 1:
                starts.append(run[0])
            last_end = run[-1]
        run = [b]
    keep = [s for i, s in enumerate(t) if (i == 0 or s - t[i - 1] > .2) and (i == len(t) - 1 or t[i + 1] - s > .2)]
    trains = [[keep[0]]]
    for a, b in zip(keep, keep[1:]):
        if b - a >= 480:
            trains.append([])
        trains[-1].append(b)
    rate, depth, count = [], [], []
    for k, w in enumerate(trains):
        if w[-1] - w[0] < 600 or any(r[s] is None for s in w) or median(r[s] for s in w) < 200:
            continue
        whole = k < len(trains) - 1 and (k > 0 or keep[0] >= 480)
        n = sum(w[0] <= s <= w[-1] for s in starts)
        rate.append(n / (w[-1] - w[0]) if whole else None)
        depth.append(median(r[s] for s in w))
        if whole:
            count.append(n)
    if len(count) >= 5 and median(count) >= 4:
        found[tag] = rate, depth
print(f"{len(found)} tags, {sum(v is not None for r, _ in found.values() for v in r)} whole hunts")


def order(x):
    s = sorted(x)
    return [s.index(v) + (s.count(v) - 1) / 2 for v in x]


def corr(x, y):
    a, b = mean(x), mean(y)
    return sum((i - a) * (j - b) for i, j in zip(x, y)) / (sum((i - a) ** 2 for i in x) * sum((j - b) ** 2 for j in y)) ** .5


data = {}
for tag, (rate, d) in found.items():
    x, y = [], []
    for k in range(len(d) - 1):
        if rate[k] is not None:
            x.append(rate[k])
            y.append(mean(abs(d[j] - d[k]) for j in range(len(d)) if j not in (k, k + 1)) - abs(d[k + 1] - d[k]))
    if len(x) >= 4:
        data.setdefault(tag[:8], []).append((order(x), order(y)))


def total(rnd=None):
    return mean(mean(corr(rnd.sample(x, len(x)) if rnd else x, y) for x, y in v) for v in data.values())


rnd, got = random.Random(5), total()
null = [total(rnd) for _ in range(1500)]
print(f"{got:+.3f} over {len(data)} dates, as high in {sum(v >= got for v in null)} of 1500, as low in {sum(v <= got for v in null)}")
