"""Recount from decimal annotations and a second MAT reader. Run after --details."""
import json
import sys
from collections import Counter
from decimal import Decimal
from itertools import pairwise
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
old = run_path(str(HERE / "turns_motion_check.py"))
load = run_path(str(HERE / "surface_chorus_check.py"))["load_sensor"]


def histories(raw, records, matches):
    freq = Counter(r["Tag"] for r in raw.values())
    take = {}
    for r in sorted(raw.values(), key=lambda r: (-freq[r["Tag"]], r["Tag"])):
        take.setdefault(r["day"], r["Tag"])
    ids = set()
    for (tag, _), group in records.items():
        if tag not in take.values():
            continue
        times = Counter(raw[i]["t"] for i in group)
        for pos in range(3, len(group)):
            key = group[pos-3:pos+1]
            rows = [raw[i] for i in key]
            if any(not x["valid"] or not x["Focal"] or times[x["t"]] != 1
                   or x["motion"] != "ok" or x["dual_credit"] != "0"
                   or abs(x["length"]-Decimal(x["Duration"])) > Decimal(".0001")
                   or x["end"] > rows[-1]["end"] for x in rows):
                continue
            if len(set(r["Whale"] for r in rows)) != 2 or any(
                    y["t"]-x["t"] > 10 for x, y in pairwise(rows)):
                continue
            peers = matches[key[-1]]
            if len(peers) == 1 and raw[peers[0]]["motion"] == "ok":
                ids.add(tuple(key + peers))
    return ids


def check(raw, p, x):
    rows = x["rows"]
    roles = [raw[i]["Whale"] for i in rows]
    assert x["code"] == "".join("AB"[r != roles[0]] for r in roles)
    assert x["switches"] == sum(u != v for u, v in pairwise(roles))
    ids = [rows[-1], x["peer"]]
    speeds = lambda keys: [float(raw[i]["vertical_ms"]) for i in keys]
    assert speeds(ids) == x["old"] and speeds(x["targets"]) == x["later"]
    assert x["selected"] == bool(x["targets"] and min(speeds(ids)) <= 0 < min(speeds(x["targets"])))
    for stop, key in [(20, "rising")] + ([(55, "long_run")] if rows[-1] == 2177 else []):
        rising = set(range(1, stop+1))
        for j, i in enumerate(ids):
            pressure = p[raw[i]["Tag"]]
            base = int(raw[i]["end"]*10)
            series = [sorted(pressure[base+k-4:base+k+1])[2] for k in range(0, stop*10+1, 10)]
            if stop == 55:
                assert series == x["extended"][j]
            rising &= {n for n in range(1, stop+1) if series[n] > series[n-1]}
        starts = sorted(s for s in rising if s-1 not in rising)
        spans = [[s-1, min(n for n in range(s, stop+2) if n not in rising)-1] for s in starts]
        assert max(spans, key=lambda span: span[1]-span[0], default=None) == x[key]
    for offset in (0, -1, 1):
        times = []
        for j, i in enumerate(ids):
            pressure = p[raw[i]["Tag"]]
            start = int(raw[i]["end"]*10) + offset*j
            z = [sorted(pressure[k-4:k+1])[2] for k in range(start-250, start+201)]
            if offset == 0:
                assert z[::10] == x["depth"][j]
            times.append(z)
        for k, result in [(250, x["now"] if not offset else x["shifts"][int(offset > 0)])] + (
                [(50, x["before"])] if not offset else []):
            prior = [z[k]-z[k-50] for z in times]
            delta = [z[k+200]-z[k] for z in times]
            assert prior == result["prior"] and delta == result["delta"]
            assert result["level"] == all(-1 <= v <= 1 for v in prior)
            assert result["deep"] == all(v >= 3 for v in delta)
            assert result["hit"] == (result["level"] and result["deep"])
            if k == 250 and result["hit"]:
                cross = [min(n for n, val in enumerate(z[k:]) if val >= z[k]+3) for z in times]
                assert [v/10 for v in cross] == result["crossing"]
                assert result["close"] == (abs(cross[0]-cross[1]) <= 20)


def main(root, output):
    if not __debug__:
        raise RuntimeError("Run without -O")
    raw, rec, counts = old["corpus"](root / "retagged.csv")
    p = {}
    for line in (HERE / "galapagos-ocean/extensions/tags.sha256").read_text().splitlines():
        digest, name = line.split()
        if name[5:8] in ("119", "090", "091"):
            tag = "sw"+name[5:9]
            fs, p[tag], _, _ = load(root / name, digest, tag)
            assert fs == 10
    sets = {int(line.split()[1]): json.loads(line.split(maxsplit=2)[2])
            for line in output.read_text().splitlines() if line.startswith("local ")}
    assert set(sets) == {1, 2}
    for tol, data in sets.items():
        matches = old["align"](raw, counts, Decimal(tol)/1000)
        _, joint = old["eligible"](raw, rec, matches)
        keys = histories(raw, rec, matches)
        assert len(data) == len(keys)
        assert keys == {tuple(x["rows"]+[x["peer"]]) for x in data}
        assert joint == {tuple(x["rows"]+[x["targets"][0], x["peer"], x["targets"][1]])
                         for x in data if x["targets"]}
        for x in data:
            check(raw, p, x)
        print("verified", tol, "ms", len(data), "histories", len(joint), "original",
              sum(x["selected"] for x in data), "selected",
              sum(x["selected"] and x["now"]["hit"] for x in data), "selected passes")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
