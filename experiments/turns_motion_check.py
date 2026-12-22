"""Rebuild eligible row IDs, motion targets and both main scores by another route.

Run after turns_motion.py --details has pinned and scored the same three files.
No imports from the forecasting code. This checks arithmetic on the same data.
"""
import csv
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import groupby
from pathlib import Path
from statistics import mean, pstdev

ROOT = Path(__file__).resolve().parent / "galapagos-ocean/extensions/dominica"


def read(path):
    with open(path, newline="", encoding="utf-8-sig") as src:
        return list(csv.DictReader(src))


def corpus(source):
    raw = dict(enumerate(read(source), 2))
    ctx = {int(r["row"]): r for r in read(ROOT / "retag_context.csv")}
    dates = {r["tag"]: r["date"] for r in read(ROOT / "deployments.csv")}
    rec = defaultdict(list)
    by_count = defaultdict(list)
    for i, r in raw.items():
        assert ctx[i]["tag"] == r["Tag"]
        r.update(ctx[i])
        r["day"] = dates[r["Tag"]]
        r["t"] = D(r["TsTo"])
        r["n"] = int(r["nClicks"])
        seq = [D(r[f"ICI{k}"] or 0) for k in range(1, min(41, r["n"]))]
        r["valid"] = bool(seq and len(seq) == r["n"]-1 and min(seq) > 0)
        r["gaps"] = seq
        r["length"] = sum(seq)
        r["end"] = r["t"] + r["length"]
        if r["valid"] and r["n"] >= 4:
            by_count[r["day"], r["n"]].append(i)
        rec[r["Tag"], r["REC"]].append(i)
    for ids in rec.values():
        ids.sort(key=lambda i: raw[i]["t"])
    return raw, rec, by_count


def align(raw, by_count, tol):
    near = defaultdict(list)
    for group in by_count.values():
        for i in group:
            for j in group:
                x, y = raw[i], raw[j]
                if (x["Tag"] != y["Tag"] and
                        max(abs(a-b) for a, b in zip(x["gaps"], y["gaps"])) <= tol):
                    near[i, y["Tag"]].append(j)
    candidates, linked = defaultdict(list), defaultdict(list)
    for (i, b), js in near.items():
        a = raw[i]["Tag"]
        if len(js) == 1 and near[js[0], a] == [i]:
            candidates[a, b].append((raw[i]["t"], raw[js[0]]["t"], i, js[0]))
    for group in candidates.values():
        for t, u, i, j in group:
            for q, r, _, _ in group:
                if (t-60 <= q < t and u-60 <= r < u and abs((u-t)-(r-q)) <= D(".1")):
                    linked[i].append(j)
                    break
    return linked


def eligible(raw, rec, linked):
    freq = Counter(r["Tag"] for r in raw.values())
    take = {}
    for tag in sorted(freq, key=lambda a: (-freq[a], a)):
        take.setdefault(next(r["day"] for r in raw.values() if r["Tag"] == tag), tag)
    solo, both = set(), set()
    for (tag, _), ids in rec.items():
        if tag not in take.values():
            continue
        times = [raw[i]["t"] for i in ids]
        ties = Counter(times)
        run = []
        for i in ids:
            r = raw[i]
            if (not r["valid"] or ties[r["t"]] > 1 or r["motion"] != "ok"
                    or r["dual_credit"] != "0" or not r["Focal"]
                    or abs(r["length"]-D(r["Duration"])) > D(".0001")):
                run.clear()
                continue
            if run and raw[run[-1]]["t"] < r["t"]-10:
                run.clear()
            run = run[-3:]+[i]
            if len(run) != 4 or len({raw[k]["Whale"] for k in run}) != 2:
                continue
            if max(raw[k]["end"] for k in run) != r["end"]:
                continue
            pos = bisect_left(times, r["end"]+8)
            if pos == len(ids) or times[pos] > r["end"]+20 or ties[times[pos]] != 1:
                continue
            f = ids[pos]
            if raw[f]["motion"] != "ok":
                continue
            key = tuple(run+[f])
            solo.add(key)
            if len(linked[i]) == 1:
                j, = linked[i]
                b = raw[j]
                for g in linked[f]:
                    z = raw[g]
                    if ((z["Tag"], z["REC"]) == (b["Tag"], b["REC"])
                            and z["motion"] == b["motion"] == "ok"
                            and b["end"] + 8 <= z["t"] <= b["end"] + 20
                            and abs((z["t"]-b["t"])-(raw[f]["t"]-r["t"])) <= D(".1")):
                        both.add(key+(j, g))
    return solo, both


def design(raw, key):
    a, b, c, d, f, *other = [raw[i] for i in key]
    wearers, future = [d], [f]
    if other:
        wearers.append(other[0])
        future.append(other[1])
    history = [a, b, c, d]
    roles = [m["Whale"] for m in history]
    x = [float(m[k]) for k in ("vertical_ms", "pitch_deg", "roll_abs_deg",
                               "heading_change_deg", "accel_norm_sd", "depth_m")
         for m in wearers]
    x += [float(a["vertical_ms"]), float(d["t"]-c["t"]), float(c["t"]-b["t"]),
          float(b["t"]-a["t"]), d["n"], sum(m["n"] for m in history),
          float(d["length"]), float(sum(m["length"] for m in history)),
          roles.count(roles[-1]), int(roles[-1] == "1"), roles.count("1"),
          len(list(groupby(roles)))-1]
    return (d["day"], x, min(float(m["vertical_ms"]) for m in future),
            min(float(m["vertical_ms"]) for m in wearers))


def forecast(train, test, length):
    """Solve in original units with variance-scaled penalty by elimination."""
    mu = mean(y for _, _, y, _ in train)
    columns = list(zip(*(x[:length] for _, x, _, _ in train)))
    active = [i for i, col in enumerate(columns) if min(col) < max(col)]
    centers = [mean(columns[i]) for i in active]
    z = [[v-m for v in columns[i]] for i, m in zip(active, centers)]
    y = [v-mu for _, _, v, _ in train]
    matrix = [[sum(a*b for a, b in zip(u, v)) for v in z+[y]] for u in z]
    for j, i in enumerate(active):
        matrix[j][j] += 10*pstdev(columns[i])**2
    for j, row in enumerate(matrix):
        row[:] = [v/row[j] for v in row]
        for k, other in enumerate(matrix):
            if k != j:
                other[:] = [b-other[j]*a for a, b in zip(row, other)]
    return [mu + sum((x[i]-m)*row[-1] for i, m, row in zip(active, centers, matrix))
            for _, x, _, _ in test]


def check(raw, name, keys, cases):
    assert set(cases) == keys, (name, keys ^ set(cases))
    data = {k: design(raw, k) for k in sorted(keys)}
    for k, (day, x, y, p) in data.items():
        d, cue, obs, base, order, pers, *_ = cases[k]
        assert day == d and x[-1] == int(cue) and y == float(obs) and p == float(pers)
    scores = []
    for day in sorted({v[0] for v in data.values()}):
        train = [v for v in data.values() if v[0] != day]
        ids = [k for k in data if data[k][0] == day]
        test = [data[k] for k in ids]
        losses = []
        for j, length in enumerate((-1, None)):
            predictions = forecast(train, test, length)
            assert all(abs(v-float(cases[k][3+j])) < 1e-8 for k, v in zip(ids, predictions))
            losses.append(mean(abs(v-r[2]) for v, r in zip(predictions, test)))
        scores.append(losses)
    print(name, len(keys), "dates", len(scores), "MAEs",
          *(f"{mean(col):.9f}" for col in zip(*scores)))
    print("positive before and after / all positive after",
          sum(p > 0 and y > 0 for _, _, y, p in data.values()),
          sum(y > 0 for _, _, y, _ in data.values()))
    if name == "joint":
        # Descriptive audit added after scoring. Several histories may point to one mark.
        changed = [k for k, (_, _, y, p) in data.items() if p <= 0 < y]
        print("nonpositive to positive, distinct target pairs, dates", len(changed),
              len({(k[4], k[6]) for k in changed}), len({data[k][0] for k in changed}))
        print("neither wearer credited on fourth",
              sum(raw[k[3]]["Focal"] == raw[k[5]]["Focal"] == "0.0" for k in keys))


if __name__ == "__main__":
    source, output = sys.argv[1:]
    raw, rec, by_count = corpus(source)
    panels = {name: {} for name in ("joint", "single", "joint-1ms")}
    with open(output) as stream:
        for line in stream:
            if line.strip() in panels:
                cases = panels[line.strip()]
            if line.startswith("case "):
                _, day, key, *values = line.split()
                ids = tuple(map(int, key.split(",")))
                assert ids not in cases
                cases[ids] = [day]+values
    single, joint = eligible(raw, rec, align(raw, by_count, D(".002")))
    _, strict = eligible(raw, rec, align(raw, by_count, D(".001")))
    for name, keys in zip(panels, (joint, single, strict)):
        check(raw, name, keys, panels[name])
