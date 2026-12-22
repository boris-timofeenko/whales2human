"""The same score by a second program that shares no code.  python -I recount.py clall.txt"""
import csv
import random
import statistics as st
import sys

T0 = {"sw02_254a": 40164, "sw02_254b": 37731, "sw02_254c": 38055, "pm10_222a": 44400, "pm10_222b": 45360, "pm10_228a": 36960,
      "pm10_228b": 43560, "sw14_119b": 1870.17, "sw15_061c": 3833.84, "sw15_078b": 1224.22, "sw15_078c": 2466.84, "sw15_078d": 3053.39,
      "sw15_090b": 1449.72, "sw15_091b": 2011.47, "sw18_140b": 2093.46, "sw21_215b": 13570.05, "sw19_241b": 4230, "sw14_106b": 12898,
      "sw14_114b": 4286, "sw15_100b": 2751, "sw17_182b": 1283, "sw17_186b": 21907, "sw19_255b": 58032, "sw19_255c": 61128}
NEAR = """sw02_254ab sw02_254ac sw02_254bc pm10_222ab pm10_228ab sw14_119ab sw15_061bc sw15_078ac sw15_078ad sw15_078cd
          sw15_090ab sw15_091ab sw18_140ab sw21_215ab sw19_241ab""".split()
AWAY = "sw17_182ab sw17_186ab sw15_078ab sw15_078bc sw14_106ab sw14_114ab sw15_100ab sw19_255bc".split()
split = lambda s: (s[:-1], s[:-2] + s[-1])
near = [split(s) for s in NEAR]
away = [split(s) for s in AWAY] + [("sw19_254a", "sw19_255b"), ("sw19_254a", "sw19_255c")]
want = {t for p in near + away for t in p}

raw = {t: {} for t in want}
with open(sys.argv[1], newline="") as f:
    for row in csv.reader(f, delimiter=" ", skipinitialspace=True):
        if len(row) >= 4 and row[2] in want and "NA" not in (row[1], row[3]) and float(row[3]) >= 20:
            raw[row[2]].setdefault(float(row[1]), float(row[3]))


def dives(tag):
    c = sorted(raw[tag].items())
    c = [c[i] for i in range(len(c)) if (i == 0 or c[i][0] - c[i - 1][0] >= .2) and (i == len(c) - 1 or c[i + 1][0] - c[i][0] >= .2)]
    trains, cur = [], [c[0]]
    for p in c[1:]:
        if p[0] - cur[-1][0] > 5:
            trains.append(cur)
            cur = []
        cur.append(p)
    trains.append(cur)
    merged = []
    for t in (t for t in trains if len(t) >= 10):
        if merged and t[0][0] - merged[-1][1] < 300:
            merged[-1][1] = t[-1][0]
        else:
            merged.append([t[0][0], t[-1][0]])
    out = []
    for s, e in merged:
        inside = [p for p in c if s <= p[0] <= e]
        if e - s < 600 or st.median(z for _, z in inside) < 200:
            continue
        by = {}
        for t, z in inside:
            by.setdefault(int((t - s) // 60), []).append(z)
        o = T0.get(tag, 0)
        if not tag.startswith("sw02") or s + o >= 55200:
            out.append((s + o, e + o, st.median(st.fmean(v) for v in by.values())))
    return out


D = {t: dives(t) for t in want}
rnd = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 5)
for name, pairs in (("Together", near), ("Apart", away)):
    use = []
    for a, b in pairs:
        w = [(i, j) for i, p in enumerate(D[a]) for j, q in enumerate(D[b]) if min(p[1], q[1]) - max(p[0], q[0]) >= 300]
        if min(len({i for i, _ in w}), len({j for _, j in w})) >= 3:
            use.append((a, b, w))
    dev = {t: [h[2] - st.fmean(x[2] for x in D[t]) for h in D[t]] for a, b, _ in use for t in (a, b)}

    def value(v):
        return sum(v[a][i] * v[b][j] for a, b, w in use for i, j in w)
    # Turning a record round does not keep the denominator fixed when one hunt has two partners, so it is worked out each time.

    def size(v):
        return sum((sum(v[a][i] ** 2 for i, _ in w) * sum(v[b][j] ** 2 for _, j in w)) ** .5 for a, b, w in use)
    got = value(dev) / size(dev)
    more = 0
    for _ in range(4999):
        t = {}
        for k, v in dev.items():
            r = rnd.randrange(len(v))
            t[k] = v[r:] + v[:r]
        more += value(t) / size(t) >= got - 1e-12
    print("%-9s %2d pairs %3d links  %+.4f  p %.4f" % (name, len(use), sum(len(w) for *_, w in use), got, (1 + more) / 5000))
