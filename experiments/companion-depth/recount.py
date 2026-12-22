"""Second program for plan.md. Shares no code with companion_depth.py. Plain loops, normal equations, own random draws.

python -I recount.py clall.txt [seed]
"""
import csv
import random
import statistics as st
import sys

DAYS = [
    [("sw02_254a", 40164), ("sw02_254b", 37731), ("sw02_254c", 38055)], [("pm10_222a", 44400), ("pm10_222b", 45360)],
    [("pm10_228a", 36960), ("pm10_228b", 43560)], [("sw14_119a", 0), ("sw14_119b", 1870.17)],
    [("sw15_061b", 0), ("sw15_061c", 3833.84)],
    [("sw15_078a", 0), ("sw15_078b", 1224.22), ("sw15_078c", 2466.84), ("sw15_078d", 3053.39)],
    [("sw15_090a", 0), ("sw15_090b", 1449.72)], [("sw15_091a", 0), ("sw15_091b", 2011.47)],
    [("sw18_140a", 0), ("sw18_140b", 2093.46)], [("sw21_215a", 0), ("sw21_215b", 13570.05)]]
raw = {t: {} for day in DAYS for t, _ in day}
with open(sys.argv[1], newline="") as f:
    r = csv.reader(f, delimiter=" ")
    next(r)
    for _, sec, tag, z in r:
        if tag in raw and "NA" not in (sec, z) and float(z) >= 20:
            raw[tag].setdefault(float(sec), float(z))


def find_hunts(tag, add):
    s = sorted(raw[tag])
    usual = [x for i, x in enumerate(s) if (i == 0 or x - s[i - 1] >= .2) and (i == len(s) - 1 or s[i + 1] - x >= .2)]
    trains, cur = [], [usual[0]]
    for x in usual[1:]:
        if x - cur[-1] > 5:
            trains.append(cur)
            cur = []
        cur.append(x)
    trains = [q for q in trains + [cur] if len(q) >= 10]
    spans = []
    for q in trains:
        if spans and q[0] - spans[-1][1] < 300:
            spans[-1][1] = q[-1]
        else:
            spans.append([q[0], q[-1]])
    out = []
    for a, b in spans:
        inside = [x for x in usual if a <= x <= b]
        if b - a >= 600 and st.median(raw[tag][x] for x in inside) >= 200 and not (tag[:8] == "sw02_254" and a + add < 55200):
            minutes = {}
            for x in inside:
                minutes.setdefault(int((x - a) / 60), []).append(raw[tag][x])
            minutes = {k: sum(v) / len(v) for k, v in minutes.items()}
            out.append({"first": a + add, "last": b + add, "min": minutes, "depth": st.median(minutes.values()),
                        "leave": a + add - sum(raw[tag][x] for x in inside[:5]) / 5 / 1.4})
    return out


def cue(h, seconds):
    return st.median(v for k, v in h["min"].items() if k >= 5 and 60 * (k + 1) <= seconds)


H = {t: find_hunts(t, add) for day in DAYS for t, add in day}
LONG = {t: [h for h in v if h["last"] - h["first"] >= 900] for t, v in H.items()}
cases = []
for d, day in enumerate(DAYS):
    for b, _ in day:
        for j in range(1, len(H[b])):
            go, link = H[b][j]["leave"], []
            for a, _ in day:
                k = max((i for i, h in enumerate(LONG[a]) if h["first"] + 900 <= go), default=None)
                if a != b and k is not None and go - LONG[a][k]["last"] <= 3600:
                    link.append((a, k, go - LONG[a][k]["first"]))
            if link:
                past = [h["depth"] for h in H[b][:j]]
                cases.append((d, b, H[b][j]["depth"], past[-1], st.mean(past[-3:]), link, go))
size = {d: sum(c[0] == d for c in cases) for d in range(len(DAYS))}


def solve(A, v):
    n = len(v)
    M = [row[:] + [x] for row, x in zip(A, v)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(M[r][i]))
        M[i], M[p] = M[p], M[i]
        for r in range(n):
            if r != i:
                f = M[r][i] / M[i][i]
                M[r] = [x - f * y for x, y in zip(M[r], M[i])]
    return [M[i][n] / M[i][i] for i in range(n)]


def coefficients(rows):
    A, v = [[0.0] * len(rows[0][0]) for _ in rows[0][0]], [0.0] * len(rows[0][0])
    for x, y, w in rows:
        for i, p in enumerate(x):
            v[i] += w * p * y
            for j, q in enumerate(x):
                A[i][j] += w * p * q
    return solve(A, v)


memo = {}


def heard(turn):
    out = []
    for i, c in enumerate(cases):
        vals = []
        for a, k, sec in c[5]:
            key = (i, a, turn[a])
            if key not in memo:
                memo[key] = cue(LONG[a][(k + turn[a]) % len(LONG[a])], sec)
            vals.append(memo[key])
        out.append(st.mean(vals))
    return out


def rows(cues, skip=None, with_cue=True):  # depths in km keep the equations well scaled
    return [([1.0, c[3] / 1000, c[4] / 1000] + ([q / 1000] if with_cue else []), c[2] / 1000, 1 / size[c[0]])
            for c, q in zip(cases, cues) if c[0] != skip]


true = heard({t: 0 for t in LONG})
slope = coefficients(rows(true))[3]
print(f"cases {len(cases)}, links {sum(len(c[5]) for c in cases)}, slope {slope:+.4f}")
err = [0, 0]
for d in size:
    for m, flag in enumerate((False, True)):
        b = coefficients(rows(true, d, flag))
        err[m] += sum(abs(c[2] / 1000 - sum(p * q for p, q in zip(b, [1.0, c[3] / 1000, c[4] / 1000, t / 1000][:len(b)])))
                      for c, t in zip(cases, true) if c[0] == d) / size[d] * 1000 / len(size)
print(f"held-out mean error: own history {err[0]:.2f} m, with the companion {err[1]:.2f} m")
random.seed(int(sys.argv[2]) if len(sys.argv) > 2 else 7)
N = 4999
null = [coefficients(rows(heard({t: random.randrange(len(v)) for t, v in LONG.items()})))[3] for _ in range(N)]
print(f"rotated mean {st.mean(null):+.4f}, p1 {(1 + sum(x >= slope for x in null)) / (N + 1):.4f} from {N} draws")
print("towards the companion:", sum((t - c[3]) * (c[2] - c[3]) > 0 for c, t in zip(cases, true)))

# After the score: the companion's next hunt, which had not left the surface when the listener did.
pick, later, latest = [], [], []
for c, t in zip(cases, true):
    v = [cue(LONG[a][k + 1], sec) for a, k, sec in c[5] if k + 1 < len(LONG[a]) and LONG[a][k + 1]["leave"] > c[6]]
    if v:
        pick.append(c)
        later.append(st.mean(v))
        latest.append(t)
size = {d: sum(c[0] == d for c in pick) for d in size}
cases = pick
print(f"cases with a next hunt {len(cases)}: slope of the latest {coefficients(rows(latest))[3]:+.4f}, "
      f"of the next {coefficients(rows(later))[3]:+.4f}")
