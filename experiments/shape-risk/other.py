"""Frozen stress test on the 22 + 51 + 33 non-birth cases of #88/#346/#804."""

import argparse
import csv
import sys
from collections import Counter, defaultdict
from fractions import Fraction as Q
from hashlib import sha256
from itertools import pairwise
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import xlrd
from pins import checked
from run import DEV, NAMES, Mark, aggregate, collect, local_controls, predict, s01

DATE = {"sw140a": "2018-05-20", "sw140b": "2018-05-20", "sw143a": "2018-05-23"}
other = "S19A/dswp-2014-2016-retagged-maor-2025.csv"


def read_other(root, manifest):
    hashes = {k: v for v, k in (r.split() for r in manifest.read_text().splitlines())}

    def checked_file(name):
        p = root / name
        if name == other and not p.exists():
            p = root / name.replace("S19A/", "S88A/")
        if sha256(p.read_bytes()).hexdigest() != hashes[name]:
            raise ValueError(name)
        return p

    seq = []
    alt = []
    with checked_file(other).open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if r["Tag"] != "sw103a":
                continue
            g = []
            for j in range(1, int(Q(r["nClicks"]))):
                if not r[f"ICI{j}"] or Q(r[f"ICI{j}"]) <= 0:
                    break
                g.append(Q(r[f"ICI{j}"]))
            assert r["Whale"] and r["REC"] and r["TsTo"]
            seq.append(Mark.make(i, r["REC"], r["Whale"], "2016-04-12", Q(r["TsTo"]), g))
    names = sorted(n for n in hashes if n.startswith("S04/"))
    assert len(names) == 27
    selected = 0
    for name in names:
        path = checked_file(name)
        sh = xlrd.open_workbook(str(path)).sheet_by_index(0)
        if path.stem in {"sw140b_Coda_27", "sw143a_Coda_8"} or not set(sh.col_values(1, 1)) <= {
            0,
            1,
        }:
            continue
        selected += 1
        tag = path.stem[:6]
        for n in range(1, sh.nrows):
            row = sh.row_values(n)
            marks = [Q(str(v)) for v in row[4:] if v != ""]
            gaps = [v - u for u, v in pairwise(marks)]
            assert all(u > 0 for u in gaps)
            (alt if tag == "sw140a" else seq).append(
                Mark.make(n + 1, path.stem, str(int(row[1])), DATE[tag], marks[0], gaps)
            )
    assert selected == 17
    return seq, alt


def transport(path, root):
    ref = checked("third_click.py")
    sys.path.insert(0, str(ref))
    import third_click as baseline

    train, _ = collect([v for v in s01(path) if v.rec[:6] in DEV])
    reftrain = baseline.opportunities(baseline.read(path))
    assert len(train) == len(reftrain) == 509
    selected, alt = read_other(root, ref / "inputs.sha256")
    results = {}
    for name, seq in [
        ("primary", selected),
        ("alternate", [v for v in selected if not v.rec.startswith("sw140b")] + alt),
    ]:
        samples, abstain = collect(seq)
        native = defaultdict(list)
        for r in seq:
            native[r.rec].append(baseline.Call(r.loc, r.rec, r.role, r.us, r.gaps, r.date))
        cases = baseline.opportunities(native)
        assert len(cases) == len(samples)
        forecasts = baseline.predict(cases, reftrain)
        assert len(forecasts) == len(samples)
        made = []
        for fc, case in zip(forecasts, samples, strict=True):
            q = fc.case
            assert (q.b.rec, q.p.row, q.a.row, q.b.row, q.features()) == (
                case.b.rec,
                case.previous.loc,
                case.a.loc,
                case.b.loc,
                case.vec,
            )
            r = predict(case, train, full=True)
            assert fc.base == r["med"] and r["Y"] == (fc.error(0) > 30000)
            made.append(r)
        assert len({z["decision"].key for z in made}) == len(made)
        if name == "primary":
            assert len(made) == 106
            assert Counter(t.b.date for t in samples) == {
                "2016-04-12": 22,
                "2018-05-20": 51,
                "2018-05-23": 33,
            }
        overview = aggregate(made, NAMES)
        by = Counter((r["Y"], int(r["C"])) for r in made)
        overview["abstentions"] = dict(abstain)
        overview["contingency"] = {str(k): v for k, v in by.items()}
        overview["base_loss"] = float(
            sum(
                sum((r["p"] - r["Y"]) ** 2 for r in made if r["decision"].b.date == d)
                / sum(r["decision"].b.date == d for r in made)
                for d in sorted({t.b.date for t in samples})
            )
            / 3
        )
        overview["controls"] = local_controls(made)
        overview["precision_differences"] = sum(r["PS_us"] != r["PS"] for r in made)
        print(
            name,
            overview["daily_n"],
            len(made),
            overview["misses"],
            overview["base_loss"],
            dict(abstain),
            "rounding changes",
            overview["precision_differences"],
        )
        for key in ("s", "P", "PS", "PS_unless_M", "PS_peer", "gate_peers"):
            entry = overview["scores"][key]
            print(key, round(entry["mean"], 8), [round(v, 6) for v in entry["per_date"].values()])
        changed = sum(r["PS_unless_M"] != r["P"] for r in made)
        print("Changed probabilities relative to P", changed)
        print("P rotation", overview["controls"]["rotate_P"])
        if name == "primary":
            for day in sorted(set(o.b.date for o in samples)):
                rows = [r for r in made if r["decision"].b.date == day]
                print(day, len(rows), sum(v["Y"] for v in rows), "misses")
                if day.startswith("2018"):
                    focal = [r for r in rows if r["decision"].b.role == "1"]
                    gain = aggregate(focal, ["PS_unless_M"])["scores"]["PS_unless_M"]["mean"]
                    print(day, "focal B", len(focal), gain)
        results[name] = overview
    return results


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Keep assertions enabled")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", type=Path)
    p.add_argument("root", type=Path, help="External root containing S04 and S19A or S88A")
    args = p.parse_args()
    transport(args.csv, args.root)
