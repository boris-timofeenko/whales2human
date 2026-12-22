"""T01. Conditional vertical speed after a four-coda exchange. Python >=3.11."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import combinations, product
from math import sqrt
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent / "galapagos-ocean/extensions/dominica"
RAW = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
CONTEXT = "dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda"
DATES = "17cb8518603603691ff54dde4b3505e41c79c8f2ef67a47d6b1da7baaf3b6304"
SEC = 10**9
MS = SEC // 1000


def read(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected version of {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


def ticks(x):
    return round(Decimal(x or "0") * SEC)


@dataclass(frozen=True)
class Mark:
    row: int
    day: str
    tag: str
    rec: str
    t: int
    gaps: tuple
    role: int
    motion: tuple
    exclude: str

    @property
    def end(self):
        return self.t + sum(self.gaps)


def load(path):
    raw = read(path, RAW)
    ctx = read(HERE / "retag_context.csv", CONTEXT)
    days = {r["tag"]: r["date"] for r in read(HERE / "deployments.csv", DATES)}
    times = Counter((r["Tag"], r["REC"], ticks(r["TsTo"])) for r in raw)
    tags = defaultdict(list)
    for i, (r, c) in enumerate(zip(raw, ctx, strict=True), 2):
        tag, rec, t = r["Tag"], r["REC"], ticks(r["TsTo"])
        if int(c["row"]) != i or tag != c["tag"]:
            raise ValueError(f"Bad motion join on row {i}")
        role, n, duration = int(r["Whale"]), int(r["nClicks"]), ticks(r["Duration"])
        gaps = tuple(ticks(r[f"ICI{k}"]) for k in range(1, min(n, 41)))
        if not 2 <= n <= 41 or min(gaps) <= 0:
            gaps = ()
        motion = ()
        if c["motion"] == "ok":
            motion = tuple(float(c[k]) for k in (
                "depth_m", "vertical_ms", "pitch_deg", "roll_abs_deg",
                "heading_change_deg", "accel_norm_sd"))
        why = ""
        if times[tag, rec, t] != 1:
            why = "tie"
        elif not r["Focal"]:
            why = "role"
        elif (role == 1) != (r["Focal"] == "1.0"):
            raise ValueError(f"Role disagreement on row {i}")
        elif not motion:
            why = "motion"
        elif c["dual_credit"] != "0":
            why = "credit"
        elif not gaps or abs(sum(gaps) - duration) > SEC // 10000:
            why = "intervals"
        tags[tag].append(Mark(i, days[tag], tag, rec, t, gaps, role, motion, why))
    return tags


def links(tags, tol):
    """Reciprocal singletons in the complete catalogue, then earlier lag support (#714)."""
    out = defaultdict(list)
    counts = Counter()
    for a, b in combinations(sorted(tags), 2):
        if tags[a][0].day != tags[b][0].day:
            continue
        cand = [(x, y) for x in tags[a] if len(x.gaps) >= 3 for y in tags[b]
                if len(x.gaps) == len(y.gaps)
                and all(abs(i-j) <= tol*MS for i, j in zip(x.gaps, y.gaps))]
        counts_both = Counter(m.row for pair in cand for m in pair)
        edges = [(x, y) for x, y in cand if counts_both[x.row] == counts_both[y.row] == 1]
        counts["unique"] += len(edges)
        for x, y in edges:
            if any(0 < x.t-u.t <= 60*SEC and 0 < y.t-v.t <= 60*SEC
                   and abs((x.t-u.t)-(y.t-v.t)) <= 100*MS for u, v in edges):
                out[x.row].append(y)
                out[y.row].append(x)
                counts["linked"] += 1
    print("match", tol, "ms", dict(counts))
    return out


@dataclass(frozen=True)
class Event:
    day: str
    t: int
    rows: tuple
    x: tuple
    switches: int
    speeds: tuple
    y: float

    @property
    def stratum(self):
        return (self.day,) + self.x[-3:]


def features(h):
    """Only fields available through the four completed marks."""
    last = h[-1]
    starts = tuple((b.t-a.t)/SEC for a, b in zip(h, h[1:]))
    n = [len(m.gaps)+1 for m in h]
    durations = [sum(m.gaps)/SEC for m in h]
    mix = (sum(m.role == 1 for m in h), int(last.role == 1),
           sum(m.role == last.role for m in h))
    switches = sum(a.role != b.role for a, b in zip(h, h[1:]))
    x = (last.motion + (h[0].motion[1],) + starts
         + (sum(n), n[-1], sum(durations), durations[-1]) + mix)
    return x, switches


def events(tags, match):
    single, paired = [], []
    audit, pairs = Counter(), Counter()
    primary = {min((a for a in tags if tags[a][0].day == day),
                   key=lambda a: (-len(tags[a]), a))
               for day in {v[0].day for v in tags.values()}}
    excerpts = defaultdict(list)
    for tag in sorted(primary):
        for m in tags[tag]:
            excerpts[tag, m.rec].append(m)
            audit[m.exclude or "valid"] += 1
    for marks in excerpts.values():
        marks.sort(key=lambda m: (m.t, m.row))
        for i in range(3, len(marks)):
            h = marks[i-3:i+1]
            a = h[-1]
            audit["four"] += 1
            if any(m.exclude for m in h) or any(
                    y.t-x.t > 10*SEC for x, y in zip(h, h[1:])):
                audit["broken"] += 1
                continue
            if len({m.role for m in h}) != 2:
                audit["mix"] += 1
                continue
            if any(m.end > a.end for m in h):
                audit["running"] += 1
                continue
            f = next((m for m in marks[i+1:] if m.t >= a.end + 8*SEC), None)
            if f is None or f.t > a.end + 20*SEC:
                audit["censored"] += 1
                continue
            if f.exclude == "tie" or not f.motion:
                audit["bad_target"] += 1
                continue
            x, switches = features(h)
            rows = tuple(m.row for m in h) + (f.row,)
            single.append(Event(a.day, a.t, rows, x, switches, (a.motion[1],), f.motion[1]))
            audit["single"] += 1
            if len(match.get(a.row, [])) != 1:
                pairs["no_unique_B"] += 1
                continue
            b, = match[a.row]
            if not b.motion:
                pairs["no_B_motion"] += 1
                continue
            g = next((m for m in match.get(f.row, []) if m.tag == b.tag and m.rec == b.rec), None)
            if g is None or not g.motion:
                pairs["no_future_B"] += 1
                continue
            if (not 8*SEC <= g.t-b.end <= 20*SEC
                    or abs((g.t-b.t)-(f.t-a.t)) > 100*MS):
                pairs["clock"] += 1
                continue
            pairs["joint"] += 1
            paired.append(Event(a.day, a.t, rows + (b.row, g.row), b.motion+x, switches,
                                (a.motion[1], b.motion[1]), min(f.motion[1], g.motion[1])))
    print("A", dict(audit))
    print("B given A", dict(pairs))
    return single, paired


def dot(x, y):
    return sum(a*b for a, b in zip(x, y, strict=True))


def solve(a, b):
    """Positive definite ridge normal equations, Cholesky factorization."""
    lower, z = [], []
    for i, row in enumerate(a):
        l = []
        for j in range(i):
            l.append((row[j] - dot(l, lower[j][:j])) / lower[j][j])
        diag = sqrt(row[i] - dot(l, l))
        z.append((b[i] - dot(l, z)) / diag)
        lower.append(l + [diag])
    w = [0.] * len(b)
    for i in reversed(range(len(b))):
        w[i] = (z[i] - sum(lower[j][i]*w[j] for j in range(i+1, len(b)))) / lower[i][i]
    return w


def predict(train, y, test):
    columns, center, scales = [], [], []
    for col in zip(*train, strict=True):
        u = sum(col)/len(col)
        s = sqrt(sum((v-u)**2 for v in col)/len(col)) if max(col) != min(col) else 0
        center.append(u)
        scales.append(s)
        columns.append([(v-u)/s if s else 0 for v in col])
    gram = [[dot(a, b) + 10*(i == j) for j, b in enumerate(columns)]
            for i, a in enumerate(columns)]
    mu = mean(y)
    w = solve(gram, [dot(a, [v-mu for v in y]) for a in columns])
    slopes = [v/s if s else 0. for v, s in zip(w, scales)]
    return [mu + dot(x, slopes) - dot(center, slopes) for x in test]


def rotate(rows, direction):
    blocks = defaultdict(list)
    for i, e in enumerate(rows):
        blocks[e.stratum].append(i)
    rotated = [None] * len(rows)
    for ids in blocks.values():
        for j, i in enumerate(ids):
            rotated[i] = rows[ids[(j+direction) % len(ids)]].switches
    return rotated


def scores(rows, details=False, verbose=False):
    rows = sorted(rows, key=lambda e: (e.day, e.t, e.rows))
    days = sorted({e.day for e in rows})
    varying = sum(len({e.switches for e in rows if e.day == d}) > 1 for d in days)
    print("n, days, varying, distinct targets, positive targets", len(rows), len(days),
          varying, len({e.rows[4] for e in rows}), sum(e.y > 0 for e in rows))
    if len(days) < 2:
        print("insufficient dates for cross-validation")
        return
    actual = [e.switches for e in rows]
    prev, nxt = rotate(rows, -1), rotate(rows, 1)
    print("rotation changes", sum(a != b for a, b in zip(actual, prev)))
    losses = []
    if verbose:
        print("date n rival order gain persistence zero previous next")
    for d in days:
        train = [i for i, e in enumerate(rows) if e.day != d]
        test = [i for i, e in enumerate(rows) if e.day == d]
        y = [rows[i].y for i in test]

        def model(cue):
            def design(ids):
                return [rows[i].x + (() if cue is None else (cue[i],)) for i in ids]
            return predict(design(train), [rows[i].y for i in train], design(test))

        rival, order = model(None), model(actual)
        forecasts = [rival, order, [min(rows[i].speeds) for i in test],
                     [0]*len(test), model(prev), model(nxt)]
        errors = [mean(abs(v-u) for u, v in zip(y, p, strict=True)) for p in forecasts]
        losses.append(errors)
        if verbose:
            print(d, len(test), *(f"{v:.6f}" for v in
                  (errors[:2] + [errors[0]-errors[1]] + errors[2:])))
        if details:
            for j, i in enumerate(test):
                e = rows[i]
                print("case", d, ",".join(map(str, e.rows)), e.switches,
                      f"{y[j]:.6f}", *(f"{p[j]:.9f}" for p in forecasts))
    averages = list(map(mean, zip(*losses)))
    print("MAE rival order persistence zero previous next", *(f"{x:.9f}" for x in averages))
    gains = [r[0]-r[1] for r in losses]
    wins = sum(v > 0 for v in gains)
    exceed = sum(dot(gains, signs) >= sum(gains)-1e-12
                 for signs in product([-1, 1], repeat=len(gains)))
    print("relative gain, winning days, one-sided flip tail",
          f"{mean(gains)/averages[0]:.4%}", wins, f"{exceed}/{2**len(days)}")
    return averages, wins, varying


def report(rows, name, details):
    print(name)
    full = scores(rows, details, True)
    if full is None:
        return
    counts = Counter(e.day for e in rows)
    top = min(counts, key=lambda d: (-counts[d], d))
    print("omit", top)
    drop = scores([e for e in rows if e.day != top])
    print("slow")
    scores([e for e in rows if max(map(abs, e.speeds)) <= .10])
    (base, order, *controls), wins, varying = full
    if len(rows) < 50 or varying < 5:
        print(name, "insufficient coverage")
    elif (order <= .98*base and order < min(controls) and wins*2 > len(counts)
          and drop and drop[0][1] < drop[0][0]):
        print(name, "exploratory candidate")
    else:
        print(name, "failed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="S19A retagged CSV")
    parser.add_argument("--details", action="store_true", help="print all held-out predictions")
    args = parser.parse_args()
    tags = load(args.source)
    single, joint = events(tags, links(tags, 2))
    report(joint, "joint", args.details)
    report(single, "single", args.details)
    _, strict = events(tags, links(tags, 1))
    report(strict, "joint-1ms", args.details)
