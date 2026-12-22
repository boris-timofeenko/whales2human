"""Second calculation of L1, L3 and L4. Usage: check.py S02.csv S782M.csv  (standard library)

Ranks replace values and each date gives the median over its groups. The date share comes from
pairs of calls: half the mean squared difference inside a date against that between dates.
"""
import csv
import random
import statistics as st
import sys
from collections import defaultdict
from math import log

random.seed(5)


def ranks(v):
    order, out, i = sorted(range(len(v)), key=v.__getitem__), [0.] * len(v), 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2
        i = j + 1
    return out


def flip(v):
    total = abs(sum(v))
    return (1 + sum(abs(sum(x if random.random() < .5 else -x for x in v)) >= total - 1e-12 for _ in range(4000))) / 4001


names = (("Pacific", "date", "clan_name", "coda_type", "coda_number"), ("Mediterranean", "date", "dialectname", "codatype", "codanum"))
for path, (sea, day, clan, kind, number) in zip(sys.argv[1:3], names):
    groups = defaultdict(list)
    for r in csv.DictReader(open(path, encoding="utf-8-sig", newline="")):
        n = int(float(r["nclicks"]))
        if len(r[day]) > 4 and 4 <= n <= 10 and r.get("codacontam", "clean") == "clean":
            gaps = [1000 * float(r[f"ICI{k}"] or 0) for k in range(1, n)]
            if min(gaps) > 0 and r[number].replace(".", "").isdigit():
                groups[(r["loc"], r[clan], r[kind], n), r[day]].append((float(r[number]), gaps))
    kept = {}
    for key, rows in groups.items():
        mid = [st.median(c) for c in zip(*(g for _, g in rows))]
        rows = sorted((q, g) for q, g in rows if all(abs(a / m - 1) <= .5 for a, m in zip(g, mid)))
        if len(rows) >= 8:
            c = list(zip(*(g for _, g in rows)))
            m = [st.fmean(v) for v in c]
            if max(m[:-1]) < 1.3 * min(m[:-1]) and m[-1] > 1.3 * st.median(m[:-1]) and all(len(set(v)) > 1 for v in c):
                kept[key] = rows
    for label, few in (("4 clicks", True), ("5 to 10 clicks", False)):
        dates = defaultdict(list)
        for ((place, _, _, n), date), rows in kept.items():
            if (n == 4) == few:
                c = [ranks(v) for v in zip(*(g for _, g in rows))]
                k = len(c) - 1
                dates[place, date].append(st.fmean(st.correlation(c[i], c[j]) for i in range(k) for j in range(i)) - st.fmean(st.correlation(c[i], c[k]) for i in range(k)))
        v = [st.median(x) for x in dates.values()]
        if len(v) >= 5:
            print(f"L1 {sea}, {label}: opening minus last {st.fmean(v):+.3f}  p {flip(v):.4f}  dates {len(v)}  above 0 on {sum(x > 0 for x in v)}")
    slope = defaultdict(lambda: [0., 0.])
    for (stratum, _), rows in kept.items():
        o, l = [log(st.fmean(g[:-1])) for _, g in rows], [log(g[-1]) for _, g in rows]
        mean = st.fmean(o)
        slope[stratum][0] += sum((a - mean) * b for a, b in zip(o, l))
        slope[stratum][1] += sum((a - mean) ** 2 for a in o)
    for name in ("Ending", "Opening"):
        value = {k: [log(g[-1]) - slope[k[0]][0] / slope[k[0]][1] * log(st.fmean(g[:-1])) if name == "Ending" else log(st.fmean(g[:-1])) for _, g in rows] for k, rows in kept.items()}
        strata = defaultdict(list)
        for (stratum, _), v in value.items():
            strata[stratum].append(v)
        inside = outside = weight = 0
        for v in strata.values():
            if len(v) >= 3:
                size = sum(map(len, v))
                inside += size * sum(len(a) * st.variance(a) for a in v) / size
                pairs = [(random.choice(a), random.choice(b)) for a, b in (random.sample(v, 2) for _ in range(20000))]
                outside += size * st.fmean((a - b) ** 2 for a, b in pairs) / 2
                weight += size
        dates = defaultdict(list)
        for (stratum, date), v in value.items():
            z, q = ranks(v), [n for n, _ in kept[stratum, date]]
            mean, sd = st.fmean(z), st.pstdev(z)
            near = [(z[i] - mean) * (z[j] - mean) / sd ** 2 for i in range(len(z)) for j in range(i) if 1 <= q[i] - q[j] <= 2]
            far = [(z[i] - mean) * (z[j] - mean) / sd ** 2 for i in range(len(z)) for j in range(i) if q[i] - q[j] >= 10]
            if len(near) >= 3 and len(far) >= 3:
                dates[stratum[0], date].append(st.fmean(near) - st.fmean(far))
        v = [st.median(x) for x in dates.values()]
        print(f"L3 L4 {sea}, {name}: dates {100 * (1 - inside / outside):.0f}% of variance; near minus far {st.fmean(v):+.3f}  p {flip(v):.4f}  dates {len(v)}")
