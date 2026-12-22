"""Second count with plain loops and no shared code. The same agent wrote both. recount.py clall.txt"""
import random
import sys
from statistics import median

rows = {}
with open(sys.argv[1]) as f:
    next(f)
    for line in f:
        _, s, tag, z = line.split()
        rows.setdefault(tag.strip('"'), {}).setdefault(float(s), None if z == "NA" else float(z))
date = {}
for tag in rows:
    date.setdefault(tag[:8], []).append(tag)
found = {}
for tag, r in rows.items():
    if len(date[tag[:8]]) > 1 or len(r) <= 100:
        continue
    t = sorted(r)
    keep = [s for i, s in enumerate(t) if (i == 0 or s - t[i - 1] > .2) and (i == len(t) - 1 or t[i + 1] - s > .2)]
    trains, now = [], [keep[0]]
    for a, b in zip(keep, keep[1:]):
        if b - a >= 480:
            trains.append(now)
            now = []
        now.append(b)
    trains.append(now)
    hunts = [(k, w) for k, w in enumerate(trains) if w[-1] - w[0] >= 600 and median(r[s] for s in w) >= 200]
    dives = []
    for (_, u), (k, w) in zip(hunts, hunts[1:]):
        if k < len(trains) - 1:                      # the last train may be cut by the end of the record
            dives.append((w[-1] - w[0], w[0] - u[-1], median(r[s] for s in t if w[0] <= s <= w[-1])))
    if len(dives) >= 4:
        found[tag] = dives
print(f"{len(found)} tags, {sum(map(len, found.values()))} dives")


def like(x):
    order = sorted(x)
    k = [order.index(v) for v in x]
    m = sum(k) / len(k)
    var = sum((v - m) ** 2 for v in k) / len(k)
    return sum((a - m) * (b - m) for a, b in zip(k, k[1:])) / var / (len(k) - 1)


rnd = random.Random(7)
for q, name in enumerate(("length", "pause", "depth")):
    s = [[v[q] for v in d] for d in found.values()]
    real = sum(map(like, s)) / len(s)
    null = [sum(like(rnd.sample(x, len(x))) for x in s) / len(s) for _ in range(2000)]
    print(f"{name:7s} {real:+.3f}, random order {sum(null) / len(null):+.3f}, as high in {sum(v >= real for v in null)} of 2000")
