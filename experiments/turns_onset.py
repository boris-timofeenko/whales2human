"""T01. Fixed-time pressure audit. Use --details only for local inspection."""
import argparse
import json
from collections import Counter, defaultdict
from itertools import accumulate
from math import isfinite
from pathlib import Path
from runpy import run_path
from statistics import median
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
tm = SimpleNamespace(**run_path(str(HERE / "turns_motion.py")))
mat = SimpleNamespace(**run_path(str(HERE / "surface_chorus.py")))
TICK = tm.SEC // 10


def opportunities(tags, links):
    """Same histories as turns_motion before any condition on later marks."""
    for day in sorted({v[0].day for v in tags.values()}):
        tag = min((k for k in tags if tags[k][0].day == day), key=lambda k: (-len(tags[k]), k))
        groups = defaultdict(list)
        for x in tags[tag]:
            groups[x.rec].append(x)
        for marks in groups.values():
            marks.sort(key=lambda x: (x.t, x.row))
            for i in range(3, len(marks)):
                h = marks[i-3:i+1]
                a = h[-1]
                if (any(x.exclude or x.end > a.end for x in h)
                        or any(y.t-x.t > 10*tm.SEC for x, y in zip(h, h[1:]))
                        or len({x.role for x in h}) != 2):
                    continue
                peers = links.get(a.row, [])
                if len(peers) == 1 and peers[0].motion:
                    yield h, peers[0]


def pressures(root):
    hashes = (HERE / "galapagos-ocean/extensions/tags.sha256").read_text().splitlines()
    out = {}
    for digest, name in map(str.split, hashes):
        if name[5:8] not in {"119", "090", "091"}:
            continue
        tag = "sw" + name[5:9]
        v = mat.mat_vectors(mat.verified(root / name, digest), (b"p", b"fs"))
        if list(v["fs"]) != [10]:
            raise ValueError(name)
        out[tag] = v["p"][:10*(mat.FLAGS.get(tag, 10**8)-30)]
    return out


def depth(p, i):
    if i < 5 or i >= len(p) or not all(map(isfinite, p[i-4:i+1])):
        raise ValueError(f"unusable pressure at {i}")
    return median(p[i-4:i+1])


def verify(m, p):
    i = m.t // TICK
    v = (depth(p, i-10)-depth(p, i-60))/5
    if max(abs(depth(p, i)-m.motion[0]), abs(v-m.motion[1])) > .0000051:
        raise ValueError(f"check tag clock or row {m.row}")


def trace(m, p, shift=0):
    t = m.end // TICK + shift
    return {i: depth(p, t+i) for i in [*range(-250, 0, 10), *range(201)]}


def test(a, b, t=0):
    """Integer tenths of a second. Only the post-cue test uses crossing times."""
    pair = a, b
    prior = [p[t]-p[t-50] for p in pair]
    delta = [p[t+200]-p[t] for p in pair]
    level = max(map(abs, prior)) <= 1
    deep = min(delta) >= 3
    crossing = [next(j for j in range(1, 201) if p[j]-p[0] >= 3)
                for p in pair] if t == 0 and level and deep else []
    return dict(prior=prior, delta=delta, level=level, deep=deep, hit=level and deep,
                crossing=[v/10 for v in crossing],
                close=bool(crossing and abs(crossing[1]-crossing[0]) <= 20))


def run(p):
    return next((s//10 for s in range(-200, 171, 10)
                 if p[s] < p[s+10] < p[s+20] < p[s+30]), None)


def joint_run(pair):
    """Longest common run of increasing one-second steps after zero, earliest tie."""
    best = None
    start = 0
    for i, (a, b) in enumerate(zip(*pair)):
        if not i or a <= pair[0][i-1] or b <= pair[1][i-1]:
            start = i
        elif best is None or i-start > best[1]-best[0]:
            best = [start, i]
    return best


def measure(h, b, future, sensors):
    a = h[-1]
    pa, pb = sensors[a.tag], sensors[b.tag]
    for m in [a, b, *future]:
        verify(m, sensors[m.tag])
    pair = trace(a, pa), trace(b, pb)
    now, before = test(*pair), test(*pair, -200)
    shifts = [test(pair[0], trace(b, pb, d)) for d in (-1, 1)]
    # Descriptive follow-up after inspecting the selected traces.
    post = [[p[i] for i in range(0, 201, 10)] for p in pair]
    extra = {}
    if a.row == 2177:
        extended = [[depth(sensors[m.tag], m.end//TICK+10*i) for i in range(56)]
                    for m in (a, b)]
        extra = dict(extended=extended, long_run=joint_run(extended))
    old = [x.motion[1] for x in (a, b)]
    later = [x.motion[1] for x in future]
    seq = "".join("A" if x.role == h[0].role else "B" for x in h)
    return dict(day=a.day, tags=[a.tag, b.tag], rows=[x.row for x in h], peer=b.row,
                targets=[x.row for x in future], end=a.end/tm.SEC, code=seq,
                switches=tm.features(h)[1], credited=[x.role == 1 for x in (a, b)],
                old=old, later=later, selected=bool(later and min(old) <= 0 < min(later)),
                lag=[(f.t-x.end)/tm.SEC for f, x in zip(future, (a, b))],
                clicks=[[(i-a.end)/tm.SEC for i in accumulate(x.gaps, initial=x.t)] for x in h],
                depth=[[p[10*i] for i in range(-25, 21)] for p in pair],
                runs=[run(p) for p in pair], now=now, before=before, shifts=shifts,
                rising=joint_run(post), **extra)


def audit(tags, sensors, tol):
    links = tm.links(tags, tol)
    _, original = tm.events(tags, links)
    index = {x.row: x for v in tags.values() for x in v}
    targets = {(e.rows[:4], e.rows[5]): [index[e.rows[4]], index[e.rows[6]]] for e in original}
    data = []
    for h, b in opportunities(tags, links):
        future = targets.pop((tuple(m.row for m in h), b.row), [])
        result = measure(h, b, future, sensors)
        if result["selected"]:
            a = h[-1]
            context = [m for m in tags[a.tag] if m.rec == a.rec and m not in h
                       and -20*tm.SEC <= m.t-a.end <= 20*tm.SEC and m.gaps]
            result["context"] = [[m.row, (m.t-a.end)/tm.SEC, (m.end-a.end)/tm.SEC]
                                 for m in context]
            print("other starts during fourth", a.row, [m.row for m in context if a.t < m.t < a.end])
        data.append(result)
    if targets or sum(bool(x["targets"]) for x in data) != len(original):
        raise ValueError("lost matched history")
    data.sort(key=lambda x: (x["day"], x["end"]))
    selected = [x for x in data if x["selected"]]
    group, prev = 0, None
    for x in selected:
        if not prev or prev["day"] != x["day"] or x["end"]-prev["end"] > 40:
            group += 1
        x["group"] = group
        prev = x
        print(x["rows"][-1], group, x["code"], x["targets"], x["runs"],
              *[round(v, 3) for v in x["now"]["prior"]+x["now"]["delta"]],
              x["now"]["crossing"])
        print("post hoc joint run", x["rising"], "extended", x.get("long_run"))
    print("tol", tol, "selected", len(selected), "unique", len({tuple(x["targets"]) for x in selected}),
          "overlap groups", group, "one already down", sum(max(x["old"]) > 0 for x in selected))
    for label, rows in (("eight-screen", selected), ("other", [x for x in data if x["targets"] and not x["selected"]]),
                        ("extra", [x for x in data if not x["targets"]])):
        for day in sorted({x["day"] for x in rows}):
            sub = [x for x in rows if x["day"] == day]
            print(label, day, len(sub), "level deep hit close",
                  *(sum(x["now"][k] for x in sub) for k in ("level", "deep", "hit", "close")),
                  "prior deep hit", *(sum(x["before"][k] for x in sub) for k in ("deep", "hit")),
                  "switches", dict(Counter(x["switches"] for x in sub)),
                  "hits", [(x["rows"][-1], x["switches"], x["now"]["crossing"])
                           for x in sub if x["now"]["hit"]])
    print("level by switches", Counter(x["switches"] for x in data if x["now"]["level"]))
    print("prior hits", [x["rows"][-1] for x in data if x["before"]["hit"]])
    for key in ("level", "deep", "hit", "close"):
        print("B shift changes", key, [[x["rows"][-1] for x in data
              if x["now"][key] != x["shifts"][i][key]] for i in range(2)])
    risk = [x for x in data if x["targets"] and min(x["old"]) <= 0]
    for label, sub in (("risk", risk), ("one down", [x for x in risk if max(x["old"]) > 0]),
                       ("2+2", [x for x in risk if x["code"].count("A") == 2]),
                       ("3+1", [x for x in risk if x["code"].count("A") != 2])):
        print(label, Counter((x["switches"], x["selected"]) for x in sub))
    return data


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("--details", action="store_true")
    args = cli.parse_args()
    marks = tm.load(args.root / "retagged.csv")
    sensors = pressures(args.root)
    for tol in (2, 1):
        data = audit(marks, sensors, tol)
        if args.details:
            print("local", tol, json.dumps(data, allow_nan=False, separators=(",", ":")))
