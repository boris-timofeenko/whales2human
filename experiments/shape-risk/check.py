"""Check the two rosters and issued probabilities with #88, #1301, #1305 and SQL."""

import csv
import io
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path
from statistics import mean, median

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run
from pins import checked


def reference(path):
    root = checked("third_click.py", "risk-availability/quick.py", "mismatch-risk/score.py")
    sys.path[:0] = [str(root / "risk-availability"), str(root / "mismatch-risk")]
    import quick
    import score

    with redirect_stdout(io.StringIO()) as counts:
        bank, late = quick.read_panels(path)
    print(counts.getvalue().strip())
    return quick, score, bank, late


def earlier(path):
    # SQL computes both predecessors first. Do not filter before lag().
    db = sqlite3.connect(":memory:")
    db.execute("create table c (id int,rec text,role text,t int,x int,y int)")
    values = {}
    with path.open(encoding="utf-8-sig", newline="") as file:
        for i, row in enumerate(csv.DictReader(file), 2):

            def ticks(value):
                u = Decimal(value) * 10_000_000
                assert int(u) == u
                return int(u)

            g = [ticks(row[f"ICI{k}"]) for k in range(1, min(int(row["nClicks"]), 3))]
            values[i] = g

            def micros(raw):
                return round(F(raw, 10))

            a, b = (list(map(micros, g)) + [None, None])[:2]
            db.execute(
                "insert into c values(?,?,?,?,?,?)",
                (i, row["REC"], row["Whale"], micros(ticks(row["TsTo"])), a, b),
            )
    sql = """
    with t as (select *,count(*) over(partition by rec,t) ties,
        lag(id) over w as p, lag(id,2) over w as older,
        lag(id) over(partition by rec order by t,id) as a
        from c window w as (partition by rec,role order by t,id))
    select b.id,b.p,b.a,o.id
    from t b join t a on a.id=b.a join t o on o.id=b.older
    where o.ties=1 and b.t-o.t<=20000000 and a.t>=o.t+o.x+o.y+100000
          and o.x between 15000 and 600000 and o.y between 15000 and 600000
    """
    valid = {b: (p, a, o) for b, p, a, o in db.execute(sql)}
    db.close()
    return values, valid


def age_check(bank, main, valid, gaps, expected, remove):
    common = []
    full = []
    medians = {}
    for q in main:
        i = q.b.row
        weights = (1500, 0, 0, 600, 15, 0, 10**7) if remove else (1500, 600, 600, 600, 15, 6, 10**7)
        x = q.features()
        ranking = sorted(
            (
                sum(a * abs(b - c) for a, b, c in zip(weights, x, r.features(), strict=True)),
                r.b.row,
                r.b.gaps[1],
            )
            for r in bank
        )
        values = [v[-1] for v in ranking[:15]]
        m = median(values)
        p = F(sum(abs(v - m) > 30000 for v in values), 15)
        y = int(abs(q.b.gaps[1] - m) > 30000)
        medians[i] = (m, y)
        if i in valid:
            prev, a, older = valid[i]
            assert (q.p.row, q.a.row) == (prev, a)
            gains = []
            for index in (prev, older):
                first, second = gaps[index]
                flag = abs(gaps[i][0] * second - 10 * m * first) > 300000 * first
                gains.append((y - p) ** 2 - (y - (5 * p + flag) / 6) ** 2)
            result = tuple(gains)
            common.append((q.day, y, *result))
        else:
            result = F(0), F(0)
        full.append((q.day, y, *result))
    for name, rows in [("common", common), ("full", full)]:
        a = expected[name]
        assert (len(rows), sum(t[1] for t in rows), sum(t[2] != t[3] for t in rows)) == (
            a["n"],
            a["misses"],
            a["changed"],
        )
        day = {d: mean(x - y for day, _, x, y in rows if day == d) for d in {t[0] for t in rows}}
        assert mean(day.values()) == F(a["difference"])
        assert day == {k: F(v["difference"]) for k, v in a["per_day"].items()}
        for i, k in [(2, "recent"), (3, "older")]:
            assert float(mean(mean(t[i] for t in rows if t[0] == d) for d in day)) == a[k]
    return medians


def direct_check(main, valid, gaps, expected):
    by = defaultdict(list)
    for q in main:
        i = q.b.row
        if i not in valid:
            continue
        p, _, o = valid[i]
        b, y = gaps[i]
        errors = [F(abs(y * gaps[r][0] - b * gaps[r][1]), gaps[r][0] * 10000) for r in (p, o)]
        by[q.day].append((i, *errors))
    daily = {}
    for d, v in by.items():
        x, y = map(mean, zip(*(t[1:] for t in v), strict=True))
        assert [float(x), float(y)] == expected["daily_ms"][d]
        daily[d] = y - x
    drops = [mean(v for d, v in daily.items() if d != day) for day in daily]
    diffs = [(b - a, loc) for v in by.values() for loc, a, b in v]
    without = [
        mean(daily.values()) + (daily[d] - (b - a)) / (len(daily) * (len(g) - 1))
        for d, g in by.items()
        for _, a, b in g
    ]
    print(
        "Direct comparison in ms, older minus recent",
        "row wins / ties / losses",
        sum(v > 0 for v, _ in diffs),
        sum(v == 0 for v, _ in diffs),
        sum(v < 0 for v, _ in diffs),
        "median paired difference",
        float(median(v for v, _ in diffs)),
        "omit one day",
        float(min(drops)),
        float(max(drops)),
        "lowest single-deletion mean",
        float(min(without)),
    )


def lean_inputs(result):
    path = Path(__file__).with_name("SixDates.lean")
    nums = re.findall(r"⟨(\d+), (\d+), (-?\d+), (\d+)⟩", path.read_text())
    data = result["quadratics"]["pre_gate"]["inequalities"]
    assert len(nums) == len(data) == 6
    for coef, vs in zip(data.values(), nums, strict=True):
        a, b, c, scale = map(int, vs)
        assert scale > 0 and (F(a, scale), F(b, scale), F(c, scale)) == tuple(
            F(coef[t]) for t in ("a", "b", "constant")
        )


def overlap(quick, score, path, bank, main, late):
    """Count identical source triples. An alternate tag does not create a new encounter."""
    key = "S01/sperm-whale-dialogues.csv"
    with redirect_stdout(io.StringIO()):
        training = score.turns(score.read(path, score.DEV, key), 100, False)
        transfer = score.turns(
            score.read(path, "091a 097a 100b 115b 133a 134a".split(), key), 100, False
        )
    for name, rows, refs in (
        ("development", bank, training),
        ("primary", main, transfer),
        ("including alternate identifiers", late, transfer),
    ):
        target = {t.lines: int(t.event) for t in refs}
        tally = Counter()
        for q, (_, _, y, _, _, _) in zip(rows, quick.issue(bank, rows), strict=True):
            triple = (q.p.row, q.a.row, q.b.row)
            if triple not in target:
                continue
            tally[y, target[triple]] += 1
        print(
            "#1305", name, "shared / source", tally.total(), len(refs), "miss, break", dict(tally)
        )


def check(path):
    quick, score, bank, late = reference(path)
    with redirect_stdout(io.StringIO()):
        ours, result = run.run(path)
    lean_inputs(result)
    cut, delta, _ = quick.brute(quick.issue(bank, bank))
    if (cut, delta) != (25017, run.DELTA):
        raise AssertionError("Unexpected trained step")
    idx = {r["decision"].b.loc: r for r in ours}
    assert set(idx) == {q.b.row for q in late}
    for q, (_, k, y, x, _, i) in zip(late, quick.issue(bank, late), strict=True):
        r = idx[i]
        assert (q.p.row, q.a.row, q.features()) == (
            r["decision"].previous.loc,
            r["decision"].a.loc,
            r["decision"].vec,
        )
        assert (k, y, x) == (15 * r["p"], r["Y"], r["x"])
    values, valid = earlier(path)
    main = [q for q in late if q.b.rec[:6] in run.LATE]
    overlap(quick, score, path, bank, main, late)
    direct_check(main, valid, values, result["direct"])
    first = age_check(bank, main, valid, values, result["age"], False)
    second = age_check(bank, main, valid, values, result["neutral"], True)
    both = set(first) & set(valid)
    assert sum(first[i][0] != second[i][0] for i in both) == result["neutral"]["new_centres"]
    assert sum(first[i][1] != second[i][1] for i in both) == result["neutral"]["new_events"]
    captures = score.read(path, [t[2:] for t in run.LATE], "S01/sperm-whale-dialogues.csv")
    statuses = Counter()
    changed = []
    for q in main:
        i = q.b.row
        rec = sorted(captures[q.b.rec], key=lambda x: x[2][0])
        j = next(j for j, x in enumerate(rec) if x[0] == i)
        end = rec[j][2][1]
        prefix = [(n, k, tuple(t for t in ts if t <= end)) for n, k, ts in rec if ts[0] <= end]
        issued = score.decide(prefix, j, 100)
        same = j >= 2 and rec[j - 2][0] == q.p.row
        ok = same and not isinstance(issued, str)
        status = "issued" if ok else "different P" if not same else issued
        statuses[status] += 1
        r = idx[i]

        def gap(j):
            return values[j][0]

        p = r["p"]
        m, y = first[i]
        discrepancy = F(gap(i), gap(q.a.row))
        agree = F(4, 5) < discrepancy < F(5, 4)
        scale = F(gap(i), gap(q.p.row))
        proxy = abs(values[q.p.row][1] * scale / 10 - m) > 30000
        s = max(F(0), p + delta) if r["x"] <= -cut and agree else p
        assert r["M"] != agree and r["C"] == proxy
        assert (5 * s + proxy) / 6 == r["PS_unless_M"]
        if r["P"] != r["PS_unless_M"]:
            changed.append((i, status))
        for base in ("P", "PS"):
            r["fallback_" + base] = r["PS_unless_M"] if ok else r[base]
    print("Availability", dict(statuses), "changes vs P", changed)
    panel = [idx[q.b.row] for q in main]
    for key in ("fallback_P", "fallback_PS"):
        g, daily = run.evaluate(panel, key)
        print(key, float(g), float(min(daily.values())))
    # An outer day is absent even while constructing the step's training labels.
    original, missing = run.collect(run.s01(path))
    assert not missing
    early = {q.b.loc: q for q in original if q.b.rec[:6] in run.DEV}
    assert len(early) == 509
    held = []
    for day in sorted({q.day for q in bank}):
        tr = [q for q in bank if q.day != day]
        cut, delta, _ = quick.brute(quick.issue(tr, tr))
        training = [early[q.b.row] for q in tr]
        for d, k, y, x, _, i in quick.issue(tr, [q for q in bank if q.day == day]):
            r = run.predict(early[i], training, cut, delta)
            assert (d, k, y, x) == (r["decision"].b.date, 15 * r["p"], r["Y"], r["x"])
            held.append(r)
    for key in ("P", "PS", "PS_unless_M", "PS_peer"):
        gain, daily = run.evaluate(held, key)
        print("Development", key, float(gain), sum(x > 0 for x in daily.values()), "days won")
    print("PASS: membership at B2, comparative controls, two lagged rosters, six quadratic rows")
    return held


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Keep assertions enabled")
    check(Path(sys.argv[1]))
