"""Boundary tests, sensitivity to one mark and removal of individual rows."""

import sys
import tempfile
from dataclasses import replace
from fractions import Fraction as Q
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import (
    DEV,
    LATE,
    Decision,
    Mark,
    aggregate,
    collect,
    days,
    evaluate,
    improvement,
    predict,
    s01,
)


def mark(i, gaps):
    return Mark.make(i, "rec", str(i % 2), "2016-01-01", Q(i), [Q(g, 1000000) for g in gaps])


def triple(i, gap, first_a=100000):
    p = mark(i, (100000, 130000))
    a = mark(i + 1, (first_a, 100000))
    b = mark(i + 2, (100000, gap))
    return Decision(p, a, b, (100000, 100000, 130000, first_a, 1000000, 2000000, 2))


def unit():
    # Exact equality at 30 ms is not a miss. 1.25 is already a mismatch.
    peers = [
        replace(triple(3 * i, 100000), b=replace(triple(3 * i, 100000).b, date="2015-01-01"))
        for i in range(15)
    ]
    q = triple(80, 130000, 125000)
    s = predict(q, peers)
    assert s["Y"] == s["C"] == 0 and s["M"] and s["p"] == 0
    t = predict(triple(80, 130001, 124999), peers)
    assert t["Y"] == 1 and not t["M"]
    assert all(s[k] == t[k] for k in ("P", "PS", "s", "p", "PS_peer"))
    r = replace(q, previous=mark(80, (100000, 130001)))
    assert predict(r, peers)["C"] == 1
    not_same = replace(peers[-1], b=replace(peers[-1].b, date=q.b.date))
    try:
        predict(q, peers[:-1] + [not_same])
    except AssertionError:
        pass
    else:
        raise AssertionError("accepted a same-date training row")
    with tempfile.TemporaryDirectory() as work:
        p = Path(work) / "invalid.csv"
        p.write_text("different version")
        try:
            list(s01(p))
        except ValueError:
            pass
        else:
            raise AssertionError("bad digest accepted")
    print("PASS 30 ms, 1.25, relative timing, no same-date peers, checksum rejection")


def stability(path):
    raw = list(s01(path))
    baseline, bad = collect(raw)
    assert not bad
    train = [q for q in baseline if q.b.rec[:6] in DEV]
    panel = [predict(q, train) for q in baseline if q.b.rec[:6] in LATE]
    before = {r["decision"].key: r for r in panel}
    key = "PS_unless_M"
    for row in panel:
        q = row["decision"]
        gap = (600000 if row["med"] < 300000 else 15000) if row["Y"] == 0 else row["med"]
        b = replace(q.b, gaps=(q.b.gaps[0], gap), raw=(q.b.raw[0], Q(gap, 10**6)))
        new = predict(replace(q, b=b), train)
        assert row["Y"] != new["Y"]
        for name in ("p", "s", "P", "PS", "PS_peer", key):
            assert new[name] == row[name]
        row["shrink"] = Q(5, 6) * row["p"]
    overall, daily = evaluate(panel, key)
    omit = [mean(v for d, v in daily.items() if d != x) for x in daily]
    print("Omit a day", float(min(omit)), float(max(omit)))
    print("Simple shrinkage", float(evaluate(panel, "shrink")[0]))
    worst = []
    for d, group in days(panel).items():
        if not any(r["Y"] for r in group):
            assert all(r[key] == r["shrink"] and not r["C"] for r in group)
            assert daily[d] == Q(11, 36) * mean(r["p"] ** 2 for r in group)
        for r in group:
            new = (daily[d] * len(group) - improvement(r, r[key])) / (len(group) - 1)
            worst.append(overall + (new - daily[d]) / len(daily))
            if new < Q(1, 200):
                print("Daily failure on dropping B", r["decision"].b.loc, d, float(new))
    print("Worst mean after one deletion", float(min(worst)))
    flips = {}
    # Each truncated Mark stores B1 to B3. Move B3 only. No retained triple takes
    # this row as P or A. The roster is independently rebuilt for each altered copy.
    assert not any(q.previous.loc == 3822 or q.a.loc == 3822 for q in baseline)
    for u in (551, 552):
        moved = []
        for mark in raw:
            v = mark
            if v.loc == 3822:
                v = replace(
                    v, gaps=(v.gaps[0], v.gaps[1] - u), raw=(v.raw[0], v.raw[1] - Q(u, 10**6))
                )
            moved.append(v)
        trials, bad = collect(moved)
        assert not bad
        revised = [predict(q, train) for q in trials if q.b.rec[:6] in LATE]
        assert list(before) == [r["decision"].key for r in revised]
        assert all(r["PS_unless_M"] == before[r["decision"].key]["PS_unless_M"] for r in revised)
        changed = [r["decision"].b.loc for r in revised if r["Y"] != before[r["decision"].key]["Y"]]
        assert changed == ([] if u == 551 else [3822])
        score = aggregate(revised, ["PS_unless_M"])["scores"]["PS_unless_M"]
        assert score["passed"] == (6 if u == 551 else 5)
        flips[str(u)] = dict(
            n=len(revised),
            changed=changed,
            mean=score["mean"],
            last_day=score["per_date"]["2016-05-13"],
        )
    print("One B3, moved earlier by microseconds", flips)
    print("PASS: masked B3, equal dates, losses and perturbations")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Keep assertions enabled")
    unit()
    stability(Path(sys.argv[1]))
