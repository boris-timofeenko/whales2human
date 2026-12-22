"""Post hoc: is the shared ending of one caller a habit, or only a likeness of calls in a row?

Usage: habit.py S19A.csv   (standard library, own reading; also a second calculation of L5)
Pairs of calls of one recording by time apart, by the same and by another local caller. Ending
is the last gap after its regression on the mean of all earlier gaps, within tag and type.
Labels are also shuffled between the calls of a recording, which keeps every ending and time.
"""
import csv
import random
import statistics as st
import sys
from collections import defaultdict
from math import log

random.seed(6)
BINS = ((0, 10), (10, 30), (30, 100), (100, 1000))
rows = []
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig", newline="")):
    n = int(r["nClicks"])
    if r["Tag"] != "sw133b" and r["Focal"] and 4 <= n <= 10 and not r["guy_coda_type"].endswith("i"):
        gaps = [1000 * float(r[f"ICI{k}"]) for k in range(1, n)]
        if min(gaps) > 0:
            rows.append(dict(tag=r["Tag"], rec=r["REC"], who=r["Whale"], t=float(r["TsTo"]), kind=(r["guy_coda_type"], n), gaps=gaps, own=float(r["Focal"]) == 1))
twice = set()  # one coda credited to the wearers of two tags: same clicks, one clock offset
own = [(i, r) for i, r in enumerate(rows) if r["own"]]
pairs = defaultdict(list)
for n, (i, a) in enumerate(own):
    for j, b in own[n + 1:]:
        if a["tag"] != b["tag"] and a["tag"][:-1] == b["tag"][:-1] and len(a["gaps"]) == len(b["gaps"]) and max(abs(x - y) for x, y in zip(a["gaps"], b["gaps"])) < 2:
            pairs[a["tag"], b["tag"]].append((a["t"] - b["t"], i, j))
for found in pairs.values():
    clock = st.median(p[0] for p in found)
    twice |= {k for p in found if abs(p[0] - clock) < 1 for k in p[1:]}
print("disputed rows left out", len(twice))
rows = [r for i, r in enumerate(rows) if i not in twice]
count = defaultdict(lambda: defaultdict(int))
for r in rows:
    count[r["tag"][:-1]][r["tag"]] += 1
keep = {max(v, key=v.get) for v in count.values()}
groups = defaultdict(list)
for r in rows:
    if r["tag"] in keep:
        groups[r["tag"], r["kind"]].append(r)
calls = defaultdict(list)
for g in groups.values():
    mid = [st.median(c) for c in zip(*(r["gaps"] for r in g))]
    g = [r for r in g if all(abs(a / m - 1) <= .5 for a, m in zip(r["gaps"], mid))]
    if len(g) < 8:
        continue
    o, l = [log(st.fmean(r["gaps"][:-1])) for r in g], [log(r["gaps"][-1]) for r in g]
    a, b = st.linear_regression(o, l)
    e = [y - a * x - b for x, y in zip(o, l)]
    for r, v, w in zip(g, e, o):
        r["Ending"], r["Opening"] = v / st.pstdev(e), (w - st.fmean(o)) / st.pstdev(o)
        calls[r["tag"], r["rec"]].append(r)


def table(name, who):
    out = defaultdict(lambda: defaultdict(list))
    for (tag, rec), g in calls.items():
        for i, a in enumerate(g):
            for j in range(i):
                gap = abs(a["t"] - g[j]["t"])
                for k, (lo, hi) in enumerate(BINS):
                    if lo < gap <= hi:
                        out[k, who[id(a)] == who[id(g[j])]][tag].append(a[name] * g[j][name])
    return out


def difference(out, k):
    same, other = out[k, True], out[k, False]
    v = [st.fmean(same[t]) - st.fmean(other[t]) for t in same if len(same[t]) >= 5 and len(other.get(t, ())) >= 5]
    return v, sum(len(same[t]) for t in same), sum(len(other[t]) for t in other)


true = {id(r): r["who"] for g in calls.values() for r in g}
print("calls", len(true), "recordings", len(calls))
for name in ("Ending", "Opening"):
    real = table(name, true)
    fake = [[] for _ in BINS]
    for _ in range(200):
        who = {}
        for g in calls.values():
            names = [r["who"] for r in g]
            random.shuffle(names)
            who.update({id(r): n for r, n in zip(g, names)})
        out = table(name, who)
        for k in range(len(BINS)):
            fake[k].append(st.fmean(difference(out, k)[0]))
    for k, (lo, hi) in enumerate(BINS):
        v, a, b = difference(real, k)
        same = st.fmean(st.fmean(x) for x in real[k, True].values() if len(x) >= 5)
        other = st.fmean(st.fmean(x) for x in real[k, False].values() if len(x) >= 5)
        p = (1 + sum(f >= st.fmean(v) for f in fake[k])) / 201
        print(f"{name:7} {lo:4}-{hi:4} s apart: same caller {same:+.3f}  another {other:+.3f}  difference {st.fmean(v):+.3f}  above 0 on {sum(x > 0 for x in v)} of {len(v)} dates  p against shuffled labels {p:.3f}  pairs {a} and {b}")
