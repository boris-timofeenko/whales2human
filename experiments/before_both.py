"""T02 #1390. Joint timing and order at a fixed tick before either onset."""

import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, combinations
import json
from pathlib import Path
from statistics import median
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import softmax
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ongoing_rhythm as src  # #1209 input digests, #1028 crosswalk and May reader

T = 10**7
Q = T // 4
EARLY = set("sw106 sw114 sw119 sw061 sw078 sw085 sw090".split())
TRIM = {"sw140b_Coda_27", "sw143a_Coda_8"}


def inputs(d, other):
    (csv,) = src.check(
        d / "S01", ["inputs.sha256"], lambda p: p == "S01/sperm-whale-dialogues.csv"
    )
    (retag,) = src.check(
        d / "S19A", ["audience-identity.sha256"], lambda p: p.startswith("S19A/")
    )
    # Restore the original local numbers rather than pooling all nonfocal calls.
    result = {}
    files = [("S01", csv), ("S19A", retag)]
    if other:
        files.append(("S81A", d / "S81A/Shane_Annotations.xlsx"))
    lookup = []
    for name, file in files:
        rows = []
        for i, r in src.annotation_rows(file):
            rec, start = r["REC"], float(r["TsTo"])
            if name == "S01" and rec.startswith("sw061b"):
                lookup.append((start, rec[6:9]))
            if rec == "sw061b00":
                (part,) = {u for s, u in lookup if abs(start - s) <= 0.0001}
                rec += "-" + part
            gaps = tuple(
                float(r.get("ICI" + str(j)) or 0) for j in range(1, int(r["nClicks"]))
            )
            mark = src.Mark(
                rec, i, str(int(r["Whale"])), start, start + float(r["Duration"]), gaps
            )
            rows.append((mark, name != "S01" and r["Focal"] in ("", None)))
        result[name] = rows
    lengths = {}
    if other:
        may = src.check(
            d / "S04",
            ["inputs.sha256", "may-audio.sha256", "sensor-shape.sha256"],
            lambda p: (
                Path(p).name.startswith(("sw140", "sw143"))
                and p.endswith((".xls", ".flac"))
            ),
        )
        sheets, paths = src.sheets(may, True)
        assert len(paths) == 30
        result["S04"] = [(m, False) for group in sheets.values() for m in group]
        lengths = {k: round(sf.info(p).duration * T) for k, p in paths.items()}
    return result, lengths


@dataclass
class Tick:
    rec: str
    time: int
    labels: tuple
    # (age, role index) for starts strictly before issue, most recent first
    past: tuple
    strict: bool
    y: int
    lines: tuple

    @property
    def date(self):
        return self.rec[:5]


def history(rows):
    if any(w == "?" for t, w in rows):
        return "missing"
    if len(set(t for t, w in rows)) != len(rows):
        return "tie"
    counts = Counter(w for t, w in rows)
    if len(counts) != 2:
        return "roles"
    if min(counts.values()) < 2:
        return "short"
    labels = tuple(counts)  # latest two distinct labels
    return labels, tuple((age / T, labels.index(w)) for age, w in rows)


def target(future):
    if len(future) >= 2:
        (a, i), (b, j) = future[:2]
        if Q <= a < 5 * Q and T // 20 <= b - a < T and {i, j} == {0, 1}:
            return 1 + 4 * j + (b - Q) // (2 * Q)
    return 0


def sample(name, rows, ends, offset=0, lead=0):
    groups = defaultdict(list)
    marked = [m for m, _ in rows]
    weak = {m for m, missing in rows if missing} | src.disputed(marked)
    cnt = Counter()
    for m in marked:
        if m.section in src.OMIT:
            cnt["omit rows"] += 1
        else:
            groups[m.section].append(m)
    result = []
    print(
        name,
        "marks",
        len(rows),
        "sections",
        len(groups),
        "missing",
        sum(u for _, u in rows),
        "weak",
        len(weak),
        "invalid",
        sum(not m.valid for m in marked),
    )
    for rec, section in sorted(groups.items()):
        g = sorted(section, key=lambda m: m.start)
        starts = [round(m.start * T) for m in g]
        end = ends.get(rec, max(round(m.end * T) for m in g))
        clicks = [list(accumulate(m.gaps, initial=m.start)) for m in g]
        # Retrospective sensitivity only. A shared click on two rows could be one mark.
        collisions = {
            (i, j)
            for i, j in combinations(range(len(g)), 2)
            if g[j].start <= g[i].end + 0.002
            and any(abs(a - b) <= 0.002 + 1e-12 for a in clicks[i] for b in clicks[j])
        }
        for tick in range(-((offset - starts[0]) // T) * T + offset, end + 1, T):
            cnt["ticks"] += 1
            lo = bisect_left(starts, tick - 15 * T)
            mid = bisect_left(starts, tick)
            memo = history(
                [(tick - starts[i], g[i].role) for i in range(mid - 1, lo - 1, -1)]
            )
            if isinstance(memo, str):
                cnt[memo] += 1
                continue
            labels, past = memo
            cnt["issued"] += 1
            stop = tick + 9 * Q + lead * T
            if end < stop:
                cnt["edge"] += 1
                continue
            hi = bisect_left(starts, stop)
            if (
                any(not m.valid or m.role == "?" for m in g[lo:hi])
                or len(set(starts[mid:hi])) < hi - mid
            ):
                cnt["quality"] += 1
                continue
            clean = not any(m in weak for m in g[lo:hi]) and not any(
                lo <= i and j < hi for i, j in collisions
            )
            fut = [
                (
                    starts[k] - tick - lead * T,
                    labels.index(g[k].role) if g[k].role in labels else 2,
                )
                for k in range(mid, hi)
            ]
            y = target(fut)
            result.append(
                Tick(
                    rec,
                    tick,
                    labels,
                    past,
                    clean,
                    y,
                    tuple(m.line for m in g[mid:hi][:2]),
                )
            )
            cnt["scored"] += 1
            cnt["switch"] += int(y > 0)
    print(name, "selection", dict(cnt))
    return result


# First start 0.30 to 1.20 s, second 0.10 to 0.90 s later, in 0.10 s steps.
A, B = np.array([(i, i + j) for i in range(3, 13) for j in range(1, 10)]).T / 10
BIN = (B[:, None] >= np.array([0.25, 0.75, 1.25, 1.75])).sum(axis=1) - 1
WEIGHTS = np.eye(4)[BIN] / np.bincount(BIN)


def features(ticks, typical, lead=0):
    """Eight alternatives. Columns 0:4 have X second, 4:8 have Y second."""
    phase = np.tile(np.arange(4), 2) / 3
    x = np.array([np.bincount([w for _, w in e.past], minlength=2) for e in ticks])
    pools = np.array(
        [
            [
                e.past[0][0],
                e.past[1][0] - e.past[0][0],
                sum(t < 1 for t, w in e.past),
                sum(t < 5 for t, w in e.past),
                len(e.past),
            ]
            for e in ticks
        ]
    )
    pooled = np.log1p(pools)
    common = np.concatenate(
        [
            np.broadcast_to(np.eye(8), (len(ticks), 8, 8)),
            pooled[:, None, :] * np.ones((1, 8, 1)),
            pooled[:, None, :] * phase[None, :, None],
        ],
        axis=2,
    )
    individual = []
    for role in range(2):
        individual.append([clock(e, role) for e in ticks])
    age, period, last = np.array(individual).T.swapaxes(1, 2)
    repeat = np.array([e.past[1][1] == 0 for e in ticks], dtype=float)
    blocks = []
    for second in (0, 1):
        first = 1 - second

        def peak(j, grid, p):
            return np.exp(-2 * (age[j, :, None] + grid + lead - p[:, None]) ** 2)

        pa = peak(first, A, period[first])
        pb = peak(second, B, period[second])
        both = period.mean(axis=0)

        def pair(u, v):
            return (peak(first, A, u) * peak(second, B, v)) @ WEIGHTS

        cols = [
            np.log1p(z)[:, None] * np.ones(4)
            for z in (
                age[first],
                age[second],
                x[:, first],
                x[:, second],
                period[first],
                period[second],
                last[first],
                last[second],
                repeat,
            )
        ]
        blocks.append(
            np.stack(
                cols
                + [
                    pa @ WEIGHTS,
                    pb @ WEIGHTS,
                    (pa * pb) @ WEIGHTS,
                    peak(first, A, last[first]) @ WEIGHTS,
                    peak(second, B, last[second]) @ WEIGHTS,
                    pair((period[first] + typical) / 2, (period[second] + typical) / 2),
                    pair(both, both),
                ],
                axis=2,
            )
        )
    return np.concatenate([common, np.concatenate(blocks, axis=1)], axis=2)


def clock(e, role):
    times = [t for t, w in e.past if w == role][:4]
    gaps = np.diff(times)
    return times[0], median(gaps), gaps[0]


def probs(z):
    return softmax(np.column_stack([np.zeros(len(z)), z]), axis=1)


NAMES = ["rate", "activity", "own", "fixed", "shared"]
COLUMNS = [[], list(range(18)), list(range(32)), list(range(33)), [*range(32), 33]]


def fit(rows, design_fn=features, columns=COLUMNS):
    typical = median(clock(e, j)[1] for e in rows for j in (0, 1))
    design = design_fn(rows, typical)
    labels = np.array([e.y for e in rows])
    counts = np.bincount(labels, minlength=9)
    assert min(counts) > 0
    base = np.log(counts[1:] / counts[0])
    goal = np.eye(9)[labels]
    models = [np.pad(base, (0, design.shape[-1] - 8))]
    for cols in columns[1:]:
        data = np.ascontiguousarray(design[:, :, cols])
        start = models[-1][cols].copy()

        def objective(b):
            p = probs(data @ b)
            loss = -np.log(p[np.arange(len(rows)), labels]).sum() + b[8:] @ b[8:]
            grad = np.einsum("ijk,ij->k", data, (p - goal)[:, 1:])
            grad[8:] += 2 * b[8:]
            return loss, grad

        bounds = [(None, None)] * len(cols)
        if cols[-1] in (32, 33):
            bounds[-1] = (0, None)
        fit = minimize(
            objective,
            start,
            jac=True,
            method="L-BFGS-B",
            bounds=bounds,
            options={"ftol": 1e-14, "gtol": 1e-7, "maxiter": 2000, "maxcor": 30},
        )
        assert fit.success, fit.message
        beta = np.zeros(design.shape[-1])
        beta[cols] = fit.x
        models.append(beta)
    weights = np.stack(models)
    cuts = [float(np.quantile(1 - probs(design @ b)[:, 0], 0.9)) for b in models]
    return typical, weights, cuts


def rounded(x):
    return np.round(x, 7).tolist()


def losses(p, y):
    return ((p - np.eye(9)[y]) ** 2).sum(axis=1)


def rotate(test, features, z, y, reference):
    groups = defaultdict(list)
    for i, e in enumerate(test):
        groups[e.rec, e.labels].append(i)
    rng = np.random.default_rng(1375)
    offsets = np.zeros((999, len(y)), int)
    movable = 0
    for ids in groups.values():
        idx = np.array(ids)
        offsets[:, idx] = idx[
            (np.arange(len(ids)) - rng.integers(len(ids), size=(999, 1))) % len(ids)
        ]
        movable += len(ids) * int(len(ids) > 1)
    days = sorted({e.date for e in test})
    n = Counter(e.date for e in test)
    wt = np.array([1 / (len(days) * n[e.date]) for e in test])
    actual = losses(probs(z), y) @ wt
    exceed = 0
    for batch in np.array_split(offsets, 37):
        alt = (z - features)[None, :, :] + features[batch]
        scores = losses(probs(alt.reshape(-1, 8)), np.tile(y, len(batch))).reshape(
            len(batch), -1
        )
        exceed += sum(scores @ wt <= actual + 1e-12)
    print(
        "rotation",
        movable,
        exceed,
        "of 999",
        "observed gain",
        round(reference - actual, 8),
    )


def evaluate(name, test, model, audit=None, lead=0):
    typical, weights, cuts = model
    x = features(test, typical, lead)
    y = np.array([e.y for e in test])
    p = np.stack([probs(x @ b) for b in weights], axis=1)
    err = np.column_stack([losses(pm, y) for pm in p.transpose(1, 0, 2)])
    timing = p[:, :, 1:].reshape(-1, 5, 2, 4).sum(axis=2)
    timing /= timing.sum(axis=2, keepdims=True)
    truth = np.eye(4)[(y - 1) % 4]
    te = ((timing - truth[:, None, :]) ** 2).sum(axis=2)
    alarm = 1 - p[:, :, 0] > cuts
    choice = p[:, :, 1:].argmax(axis=2) + 1
    right = choice == y[:, None]
    switch = y[:, None] > 0
    hit = alarm & switch
    order = (choice - 1) // 4 == (y[:, None] - 1) // 4
    stats = []
    conditional = []
    days = sorted({e.date for e in test})
    for day in days:
        idx = np.array([e.date == day for e in test])
        yes = idx & (y > 0)
        stats.append(err[idx].mean(axis=0))
        if yes.any():
            conditional.append(te[yes].mean(axis=0))
        print(
            name,
            day,
            int(idx.sum()),
            int(yes.sum()),
            rounded(stats[-1]),
            rounded(conditional[-1]) if yes.any() else "-",
        )
    z = np.array(stats)
    delta = z[:, 2] - z[:, 4]
    print(
        name,
        "equal",
        len(test),
        int(switch.sum()),
        rounded(z.mean(axis=0)),
        "when",
        rounded(np.mean(conditional, axis=0)) if conditional else "-",
        "wins",
        sum(delta > 0),
        "delete",
        rounded((sum(delta) - delta) / (len(days) - 1)) if len(days) > 1 else "-",
    )
    print(
        name,
        "alarm false real order exact",
        *(
            a.sum(axis=0).tolist()
            for a in (alarm, alarm & ~switch, hit, hit & order, hit & right)
        ),
    )
    if name == "later":
        rotate(
            test, x[:, :, -1] * weights[-1, -1], x @ weights[-1], y, z.mean(axis=0)[2]
        )
    if audit:
        print(
            json.dumps(
                dict(name=name, typical=typical, beta=weights.tolist(), cuts=cuts)
            ),
            file=audit,
        )
        for e, pred in zip(test, p):
            print(json.dumps(dict(**vars(e), p=pred.tolist())), file=audit)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--other", action="store_true")
    parser.add_argument("--audit", type=Path)
    args = parser.parse_args()
    audit = args.audit.open("x") if args.audit else None
    data, ends = inputs(args.data, args.other)
    rows = sample("S19A", data["S19A"], ends)
    dev = [e for e in rows if e.date in EARLY]
    late = [e for e in rows if e.date not in EARLY]
    print("models", NAMES, "train", len(dev), sum(e.y > 0 for e in dev))
    for day in sorted(EARLY):
        fold = fit([e for e in dev if e.date != day])
        evaluate("fold", [e for e in dev if e.date == day], fold)
    final = fit(dev)
    print(
        "train median",
        final[0],
        "last slopes",
        rounded(final[1][3:, 32:]),
        "cut",
        rounded(final[2]),
    )
    evaluate("later", late, final, audit)
    half = sample("shift", data["S19A"], ends, 2 * Q)
    evaluate("shift", [e for e in half if e.date not in EARLY], final)
    evaluate("strict", [e for e in late if e.strict], final)
    first = {
        min(e.rec[:6] for e in late if e.date == d) for d in {e.date for e in late}
    }
    evaluate("one-tag", [e for e in late if e.rec[:6] in first], final)
    if args.other:
        for name in ("S01", "S81A", "S04"):
            test = [e for e in sample(name, data[name], ends) if e.date not in EARLY]
            evaluate(name, test, final)
            if name == "S04":
                evaluate("trim", [e for e in test if e.rec not in TRIM], final)
    if audit:
        audit.close()


if __name__ == "__main__":
    main()
