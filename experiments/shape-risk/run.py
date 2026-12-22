"""Standalone reconstruction of the proposed forecast from S01. Standard library only.

Gap attributes are integer microseconds; exact first two printed gaps (in seconds)
are retained separately to evaluate dimensionless ratios without rounding.
All portable scores below use rational arithmetic.
"""

import argparse
import csv
import json
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import mean, median

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DEV = dict(
    zip(
        "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split(),
        "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31".split(),
        strict=True,
    )
)
LATE = dict(
    zip(
        "sw091b sw097a sw100b sw115b sw133b sw134a".split(),
        "2015-04-01 2015-04-07 2015-04-10 2016-04-24 2016-05-12 2016-05-13".split(),
        strict=True,
    )
)
VIEWS = {**LATE, **{k[:-1] + "a": v for k, v in LATE.items() if k[2:5] in ("091", "100", "133")}}
GOAL = Q(1, 200)
DELTA = -Q(740277, 4162040)


@dataclass(frozen=True)
class Mark:
    loc: int
    rec: str
    role: str
    date: str
    us: int
    gaps: tuple
    raw: tuple

    @classmethod
    def make(cls, i, rec, role, date, onset, intervals):
        return cls(
            i,
            rec,
            role,
            date,
            round(onset * 10**6),
            tuple(round(v * 10**6) for v in intervals),
            tuple(intervals),
        )


@dataclass(frozen=True)
class Decision:
    previous: Mark
    a: Mark
    b: Mark
    vec: tuple

    @property
    def key(self):
        return (self.b.rec, self.b.loc)

    @property
    def group(self):
        return (self.b.rec, self.b.role, self.a.role)


def s01(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected S01 dialogue CSV")
    tags = {**DEV, **VIEWS}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            rec = r["REC"]
            if rec[:6] not in tags:
                continue
            raw = [Q(r["ICI" + str(k)]) for k in range(1, min(int(r["nClicks"]), 3))]
            yield Mark.make(i, rec, r["Whale"], tags[rec[:6]], Q(r["TsTo"]), raw)


def collect(marks):
    by = defaultdict(list)
    for v in marks:
        by[v.rec].append(v)
    issued = []
    bad = Counter()
    for seq in by.values():
        seq.sort(key=lambda e: (e.us, e.loc))
        cnt = Counter(x.us for x in seq)
        previous = {}
        for k, b in enumerate(seq):
            p = previous.get(b.role)
            previous[b.role] = b
            if not p or seq[k - 1].role == b.role:
                continue
            a = seq[k - 1]
            if not (cnt[p.us] == cnt[a.us] == cnt[b.us] == 1):
                continue
            if b.us - p.us > 20_000_000 or b.us - a.us > 5_000_000:
                continue
            known = (*p.gaps[:2], *a.gaps[:2], *b.gaps[:1])
            if len(known) != 5 or min(known) < 15_000 or max(known) > 600_000:
                continue
            if p.us + sum(p.gaps[:2]) + 100000 > a.us or a.us + sum(a.gaps[:2]) + 100000 > b.us:
                continue
            if b.us - a.us <= 1000000 and abs(a.gaps[0] - b.gaps[0]) <= 2000:
                continue
            window = sum(v.us >= b.us - 5000000 for v in seq[:k])
            vec = (b.gaps[0], *p.gaps[:2], a.gaps[0], b.us - a.us, b.us - p.us, window)
            if len(b.gaps) < 2 or not 15000 <= b.gaps[1] <= 600000:
                bad[b.date] += 1
                continue
            issued.append(Decision(p, a, b, vec))
    return sorted(issued, key=lambda t: (t.b.date, t.b.rec, t.b.us, t.b.loc)), bad


def predict(q, bank, cut=25017, delta=DELTA, full=False):
    w = (1500, 600, 600, 600, 15, 6, 10**7)

    def rank(j):
        return sum(abs(h - k) * v for h, k, v in zip(q.vec, j.vec, w, strict=True)), j.b.loc

    peers = sorted((j for j in bank if j.b.date != q.b.date), key=rank)[:15]
    assert len(peers) == 15
    forecast = median(j.b.gaps[1] for j in peers)
    p = Q(sum(abs(j.b.gaps[1] - forecast) > 30000 for j in peers), 15)
    ctr = median(j.a.gaps[1] for j in peers)
    spread = median(abs(j.a.gaps[1] - ctr) for j in peers)
    gate = spread + (-cut if delta < 0 else cut)

    def trigger(a):
        diff = abs(a.gaps[1] - ctr)
        return diff <= gate if delta < 0 else diff >= gate

    def mismatched(a):
        x = q.b.raw[0]
        y = a.raw[0]
        return 4 * max(x, y) >= 5 * min(x, y)

    def copy(r, rounded=False):
        if rounded:
            return abs(q.b.gaps[0] * r.gaps[1] - forecast * r.gaps[0]) > 30000 * r.gaps[0]
        return abs(1000000 * q.b.raw[0] * r.raw[1] - forecast * r.raw[0]) > 30000 * r.raw[0]

    shift = min(Q(1), max(Q(), p + delta)) - p
    C = Q(copy(q.previous))
    T = trigger(q.a)
    M = mismatched(q.a)
    s = p + shift * T
    u = p + shift * (T and not M)
    e = p + shift * mean(Q(trigger(v.a)) for v in peers)
    P = (5 * p + C) / 6
    PS = (5 * s + C) / 6
    update = (5 * u + C) / 6
    no_second = (5 * (e if not M else p) + C) / 6
    no_both = (
        5 * (p + shift * mean(Q(trigger(v.a) and not mismatched(v.a)) for v in peers)) + C
    ) / 6
    z = dict(
        p=p,
        s=s,
        P=P,
        PS=PS,
        PS_unless_M=update,
        PS_peer=(5 * e + C) / 6,
        PS_if_M=P if not M else PS,
        P_10=(9 * p + C) / 10,
        PS_10=(9 * s + C) / 10,
        PS_M=(9 * PS + M) / 10,
        PS_us=(5 * s + copy(q.previous, True)) / 6,
        A=(5 * p + copy(q.a)) / 6,
        constant_tempo=(5 * p + (abs(10**6 * q.b.raw[0] - forecast) > 30000)) / 6,
        prior_time=(5 * p + (abs(10**6 * q.previous.raw[1] - forecast) > 30000)) / 6,
        gate_no_A3=no_second,
        gate_peers=no_both,
        pre_gate=u,
    )
    if full:
        # Return only as a local diagnostic, never use B3 to issue any forecast.
        z.update(copy=copy, trigger=trigger, mismatched=mismatched)
    z.update(
        C=C,
        T=T,
        M=M,
        med=forecast,
        shift=shift,
        x=abs(q.a.gaps[1] - ctr) - spread,
        Y=int(abs(q.b.gaps[1] - forecast) > 30000),
        decision=q,
    )
    return z


def days(records):
    out = defaultdict(list)
    for r in records:
        out[r["decision"].b.date].append(r)
    return dict(sorted(out.items()))


def improvement(r, value):
    return (r["p"] - r["Y"]) ** 2 - (value - r["Y"]) ** 2


def evaluate(records, name):
    by = days(records)
    g = {d: mean(improvement(r, r[name]) for r in rows) for d, rows in by.items()}
    return mean(g.values()), g


def aggregate(records, keys):
    tests = {}
    for key in keys:
        val, d = evaluate(records, key)
        tests[key] = dict(
            mean=float(val),
            fraction=str(val),
            per_date={k: float(t) for k, t in d.items()},
            daily_exact={k: str(t) for k, t in d.items()},
            min=float(min(d.values())),
            passed=sum(t >= GOAL for t in d.values()),
        )
    return dict(
        n=len(records),
        misses=sum(r["Y"] for r in records),
        daily_n=[len(v) for v in days(records).values()],
        scores=tests,
    )


def price(records):
    # For each row q(l)=(1-l)*s+l*C the saving is const + b*l - a*l*l.
    from decimal import Decimal, localcontext

    def dec(n):
        return Decimal(n.numerator) / n.denominator

    output = {}
    for rule in ["p", "s", "pre_gate"]:
        inequalities = {}
        with localcontext() as ctx:
            ctx.prec = 50
            left = Decimal(0)
            right = Decimal(1)
            for date, group in days(records).items():
                a = mean((r["C"] - r[rule]) ** 2 for r in group)
                b = 2 * mean((r["C"] - r[rule]) * (r["Y"] - r[rule]) for r in group)
                k = mean(improvement(r, r[rule]) for r in group) - GOAL
                assert k + b / 6 - a / 36 >= 0
                if not a:
                    assert not b and k >= 0
                    continue
                root = dec(b * b + 4 * a * k).sqrt()
                lo = (dec(b) - root) / (2 * dec(a))
                hi = (dec(b) + root) / (2 * dec(a))
                left = max(left, lo)
                right = min(right, hi)
                inequalities[date] = dict(
                    a=str(a), b=str(b), constant=str(k), roots=[str(lo), str(hi)]
                )
            # For fixed rounded inner endpoints, prove all intermediate values by concavity.
            import math

            L = Q(math.ceil(left * 10**7), 10**7)
            U = Q(math.floor(right * 10**7), 10**7)

            def acceptable(x, inequalities=inequalities):
                return all(
                    Q(t["constant"]) + Q(t["b"]) * x - Q(t["a"]) * x * x >= 0
                    for t in inequalities.values()
                )

            assert L <= Q(1, 6) <= U and acceptable(L) and acceptable(U)
            assert not acceptable(L - Q(1, 10**7)) and not acceptable(U + Q(1, 10**7))
            output[rule] = dict(
                inequalities=inequalities, inner=[float(L), float(U)], exact_inner=[str(L), str(U)]
            )
    return output


def local_controls(panel):
    # A block contains one recorder and ordered role pair. The receiver's forecast stays fixed.
    from bisect import bisect_right

    blocks = defaultdict(list)
    for r in panel:
        blocks[r["decision"].group].append(r)
    N = {d: len(v) for d, v in days(panel).items()}

    def alternate(dest, src, kind):
        q = src["decision"]
        if kind == "rotate_P":
            return (5 * dest["pre_gate"] + dest["copy"](q.previous)) / 6
        if kind == "shift_gate":
            on = src["T"] and not src["M"]
        elif kind == "shift_trigger":
            on = src["T"]
        elif kind == "raw_A3":
            on = dest["trigger"](q.a)
        elif kind == "opening":
            on = dest["T"] and not dest["mismatched"](q.a)
        elif kind == "raw_gate":
            on = dest["trigger"](q.a) and not dest["mismatched"](q.a)
        elif kind == "second":
            on = dest["trigger"](q.a) and not dest["M"]
        else:
            raise ValueError(kind)
        return dest["P"] + Q(5, 6) * dest["shift"] * on

    def counts(lists):
        y = Counter([Q()])
        for v, _ in lists:
            new = Counter()
            for x, w in y.items():
                for t, k in v.items():
                    new[x + t] += k * w
            y = new
        keys = sorted(y)
        ss = []
        num = 0
        for t in keys:
            num += y[t]
            ss.append(num)
        return y, keys, ss

    out = {}
    for kind in (
        "shift_gate",
        "raw_gate",
        "opening",
        "second",
        "rotate_P",
        "shift_trigger",
        "raw_A3",
    ):
        total = Q()
        prior = Q()
        base = Q()
        vary = []
        variable_rows = 0
        for g in blocks.values():
            n = len(g)
            d = g[0]["decision"].b.date
            v = [
                sum(improvement(r, alternate(r, g[j - h], kind)) for j, r in enumerate(g))
                / (len(N) * N[d])
                for h in range(n)
            ]
            base += v[0]
            total += v[0] - mean(v[1:] or v)
            prior += v[0] - v[1 % n]
            if len(set(v)) > 1:
                variable_rows += n
                vary.append((Counter(v[0] - x for x in v), n))
        name = "PS" if kind in ("shift_trigger", "raw_A3") else "PS_unless_M"
        assert base == evaluate(panel, name)[0]
        z = dict(
            nonzero=float(total),
            nonzero_fraction=str(total),
            one=float(prior),
            affected_blocks=len(vary),
            block_rows=variable_rows,
        )
        # Count all independent cyclic offsets including zero by two exact half sums.
        sides = [[], []]
        cost = [1, 1]
        for o in sorted(vary, key=lambda c: -len(c[0])):
            i = int(cost[0] > cost[1])
            sides[i].append(o)
            cost[i] *= len(o[0])
        if max(cost) <= 200000:
            w, _, _ = counts(sides[0])
            _, keys, ss = counts(sides[1])
            as_good = sum(k * ss[bisect_right(keys, -u) - 1] for u, k in w.items() if keys[0] <= -u)
            n = ss[-1] * w.total()
            z.update(total=n, as_good=as_good, tail=str(Q(as_good, n)), share=float(Q(as_good, n)))
        out[kind] = z
    return out


NAMES = "p s P PS PS_unless_M PS_peer PS_if_M P_10 PS_10 PS_M PS_us A constant_tempo prior_time gate_no_A3 gate_peers pre_gate".split()


def compare_age(panel, marks):
    """Replace only the history used for C. Never skip a failed older opening."""
    history = defaultdict(list)
    starts = Counter((t.rec, t.us) for t in marks)
    for t in marks:
        history[t.rec, t.role].append(t)
    for seq in history.values():
        seq.sort(key=lambda x: (x.us, x.loc))
    available = []
    rejected = Counter()
    full = []
    for row in panel:
        q = row["decision"]
        seq = history[q.b.rec, q.b.role]
        j = seq.index(q.b)
        assert j >= 1 and seq[j - 1] == q.previous
        old = seq[j - 2] if j >= 2 else None
        why = None
        if old is None:
            why = "no older opening"
        elif starts[old.rec, old.us] != 1:
            why = "tied start"
        elif q.b.us - old.us > 20_000_000:
            why = "older than 20 s"
        elif len(old.gaps) < 2 or not all(15000 <= v <= 600000 for v in old.gaps[:2]):
            why = "invalid opening"
        elif old.us + sum(old.gaps[:2]) + 100000 > q.a.us:
            why = "short lead"
        if why:
            rejected[why] += 1
            full.append(dict(row, recent=row["p"], older=row["p"]))
        else:
            prior = (5 * row["p"] + row["copy"](old)) / 6
            sample = dict(row, recent=row["P"], older=prior, old_id=old.loc)
            available.append(sample)
            full.append(sample)

    def summarize(batch):
        latest, d1 = evaluate(batch, "recent")
        older, d2 = evaluate(batch, "older")
        diff = {d: d1[d] - d2[d] for d in d1}
        return dict(
            n=len(batch),
            misses=sum(v["Y"] for v in batch),
            changed=sum(v["recent"] != v["older"] for v in batch),
            recent=float(latest),
            older=float(older),
            difference=str(latest - older),
            per_day={d: dict(n=len(g), difference=str(diff[d])) for d, g in days(batch).items()},
        )

    return dict(
        common=summarize(available), full=summarize(full), refusals=dict(rejected)
    ), available


def neutral_distance(panel, bank, matched, marks):
    """Hold the roster fixed, remove both P gaps and the P start lag from matching."""

    def drop_p(q):
        return replace(q, vec=tuple(v if j not in (1, 2, 5) else 0 for j, v in enumerate(q.vec)))

    reduced = [drop_p(q) for q in bank]
    new = [predict(drop_p(r["decision"]), reduced, full=True) for r in panel]
    result, chosen = compare_age(new, marks)
    assert [(r["decision"].key, r["old_id"]) for r in matched] == [
        (r["decision"].key, r["old_id"]) for r in chosen
    ]
    result["new_centres"] = sum(a["med"] != b["med"] for a, b in zip(matched, chosen, strict=True))
    result["new_events"] = sum(a["Y"] != b["Y"] for a, b in zip(matched, chosen, strict=True))
    return result


def direct_errors(matched, marks):
    """Compare predictions of the gap itself on the same rows, without clipping."""
    by_id = {r.loc: r for r in marks}
    daily = {}
    for day, group in days(matched).items():
        pairs = []
        for row in group:
            q = row["decision"]
            projections = (q.previous, by_id[row["old_id"]])
            pairs.append(
                [1000 * abs(q.b.raw[1] - q.b.raw[0] * t.raw[1] / t.raw[0]) for t in projections]
            )
        daily[day] = tuple(map(mean, zip(*pairs, strict=True)))
    recent, older = map(mean, zip(*daily.values(), strict=True))
    return dict(
        recent_ms=float(recent),
        older_ms=float(older),
        recent_wins=sum(x < y for x, y in daily.values()),
        daily_ms={day: list(map(float, g)) for day, g in daily.items()},
    )


def run(path, show=False):
    marks = list(s01(path))
    allq, bad = collect(marks)
    assert not bad
    bank = [q for q in allq if q.b.rec[:6] in DEV]
    remaining = [q for q in allq if q.b.rec[:6] in VIEWS]
    assert (len(bank), len(remaining)) == (509, 177)
    forecast = [predict(q, bank, full=True) for q in remaining]
    views = {}
    for triple in product("ba", repeat=3):
        v = "".join(triple)
        selected = {"sw097a", "sw115b", "sw134a"} | {
            "sw" + tag + letter for tag, letter in zip(["091", "100", "133"], triple, strict=True)
        }
        records = [z for z in forecast if z["decision"].b.rec[:6] in selected]
        views[v] = aggregate(records, NAMES)
    main = [v for v in forecast if v["decision"].b.rec[:6] in LATE]
    assert len(main) == 133 and views["bbb"]["daily_n"] == [37, 9, 40, 10, 26, 11]
    assert abs(views["bbb"]["scores"]["s"]["mean"] - 0.00315623163821) < 1e-12
    both = Counter((r["Y"], int(r["C"])) for r in main)
    different = [r["decision"].b.loc for r in main if r["PS_unless_M"] != r["P"]]
    controls = local_controls(main)
    result = dict(
        views=views,
        quadratics=price(main),
        controls=controls,
        confusion={str(k): v for k, v in both.items()},
        changed_vs_P=different,
    )
    age, matched = compare_age(main, marks)
    result["age"] = age
    result["direct"] = direct_errors(matched, marks)
    print("Direct gap errors", result["direct"])
    result["neutral"] = neutral_distance(main, bank, matched, marks)
    for mode in ("age", "neutral"):
        common = result[mode]["common"]
        diff = {d: Q(s["difference"]) for d, s in common["per_day"].items()}
        common["omit"] = {d: float(mean(v for k, v in diff.items() if k != d)) for d in diff}
    print("Without P in distance", result["neutral"]["common"])
    print(
        "New medians and events", result["neutral"]["new_centres"], result["neutral"]["new_events"]
    )
    base = mean(mean((r["p"] - r["Y"]) ** 2 for r in g) for g in days(main).values())
    flat = mean(mean((Q(159, 509) - r["Y"]) ** 2 for r in g) for g in days(main).values())
    result["loss"] = dict(
        base=float(base),
        combined=float(base - evaluate(main, "PS_unless_M")[0]),
        constant=float(flat),
    )
    print("S01. Rows, event count", len(main), sum(r["Y"] for r in main))
    print("Changes vs P", different)
    print("Actual miss, transported miss", sorted(both.items()))
    for name in NAMES:
        a = views["bbb"]["scores"][name]
        print(f"{name:16} {a['mean']:+.9f} min {a['min']:+.9f} dates at target {a['passed']}")
    print("All-date intervals", {k: v["inner"] for k, v in result["quadratics"].items()})
    for key, value in controls.items():
        print(key, value["nonzero"], value.get("share"))
    print("losses", result["loss"])
    print("day, n, misses, P alone, combined, changed vs P")
    for day, g in days(main).items():
        print(
            day,
            len(g),
            sum(r["Y"] for r in g),
            float(evaluate(g, "P")[0]),
            float(evaluate(g, "PS_unless_M")[0]),
            sum(r["P"] != r["PS_unless_M"] for r in g),
        )
    for key in ("common", "full", "refusals"):
        print("age", key, age[key])
    if show:
        previous = {r["decision"].key: r["old_id"] for r in matched}
        for r in main:
            t = r["decision"]
            print(
                "case",
                t.b.date,
                t.previous.loc,
                t.a.loc,
                t.b.loc,
                r["Y"],
                r["p"],
                r["P"],
                r["PS_unless_M"],
                previous.get(t.key, "-"),
            )
    return forecast, result


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Keep assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument(
        "--cases", action="store_true", help="Print main row numbers and probabilities"
    )
    parser.add_argument("--out", type=Path, help="New aggregate JSON file outside the repository")
    args = parser.parse_args()
    _, results = run(args.csv, args.cases)
    if args.out:
        if args.out.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
            raise SystemExit("Choose a new file outside the repository")
        with args.out.open("x") as fp:
            json.dump(results, fp, indent=2, allow_nan=False)
            fp.write("\n")
