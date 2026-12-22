"""T02 #1390. Post hoc recency and label checks. See before-both-checks.md."""

import argparse
from collections import defaultdict
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import before_both as m


def expanded(events, typical):
    x = m.features(events, typical)
    b = np.tile(np.arange(4), 2) / 3
    age = np.array([[m.clock(e, j)[0] for j in (0, 1)] for e in events])
    flags = np.eye(7)[np.digitize(age, [1, 2, 3, 4, 6, 10])]
    # Proposed first, then proposed second.
    x1 = np.concatenate([flags[:, 1, :], flags[:, 0, :]], axis=1)
    x2 = np.concatenate([flags[:, 0, :], flags[:, 1, :]], axis=1)
    agebands = np.repeat(np.stack([x1, x2], axis=1), 4, axis=1)
    return np.concatenate([x, agebands, agebands * b[None, :, None]], axis=-1)


def challenge(train, test):
    raw = list(range(27))
    two = list(range(32))
    bands = list(range(34, 62))
    models = {
        "recency": [*range(22), 26],
        "raw": raw,
        "own": two,
        "bands": raw + bands,
        "bands-own": two + bands,
        "bands-shared": two + bands + [33],
    }
    typical, beta, cut = m.fit(train, expanded, [[], *models.values()])
    design = expanded(test, typical)
    y = np.array([e.y for e in test])
    days = np.array([e.date for e in test])
    one = np.eye(4)[(y - 1) % 4]
    for j, key in enumerate(models, 1):
        p = m.probs(design @ beta[j])
        when = p[:, 1:].reshape(-1, 2, 4).sum(axis=1)
        when /= when.sum(axis=1, keepdims=True)
        loss = m.losses(p, y)
        te = ((when - one) ** 2).sum(axis=1)
        daily = [
            (loss[days == d].mean(), te[(days == d) & (y > 0)].mean())
            for d in sorted(set(days))
        ]
        alarm = 1 - p[:, 0] > cut[j]
        choice = 1 + p[:, 1:].argmax(axis=1)
        print(
            key,
            "dates",
            m.rounded(np.array(daily)[:, 0]),
            "mean",
            m.rounded(np.mean(daily, axis=0)),
            "alarms false exact",
            alarm.sum(),
            sum(alarm & (y == 0)),
            sum(alarm & (choice == y)),
        )


def examples(test, model, rows):
    marks = {r.line: r for r, _ in rows}
    x = m.features(test, model[0])
    y = np.array([e.y for e in test])
    for key, beta in zip(m.NAMES, model[1]):
        p = m.probs(x @ beta)
        who = p[:, 1:].reshape(-1, 2, 4)
        print(
            key,
            "on switches order / bin / joint separately",
            sum((y > 0) & (who.sum(axis=2).argmax(axis=1) == (y - 1) // 4)),
            sum((y > 0) & (who.sum(axis=1).argmax(axis=1) == (y - 1) % 4)),
            sum(y == p[:, 1:].argmax(axis=1) + 1),
        )
    p = m.probs(x @ model[1][2])
    choice = p[:, 1:].argmax(axis=1) + 1
    for selection in (choice == y, y == 0, (choice != y) & (y > 0)):
        i = np.argmin(np.where(selection, p[:, 0], np.inf))
        e = test[i]
        print(
            "example",
            e.rec,
            e.time / m.T,
            e.labels,
            e.lines,
            "lead",
            [round(marks[j].start - e.time / m.T, 6) for j in e.lines],
            "actual",
            e.y,
            "prediction",
            choice[i],
            m.rounded(p[i]),
        )
    # Flag even possible repeats. Matching individual gap trains may overcount.
    for index in (0, 1):
        by = defaultdict(list)
        for e in test:
            if e.y:
                r = marks[e.lines[index]]
                by[e.date, len(r.gaps)].append(r)
        mask = [
            r
            for g in by.values()
            for r in g
            if any(
                r.section[:6] != s.section[:6]
                and max(abs(a - b) for a, b in zip(r.gaps, s.gaps)) <= 0.002 + 1e-12
                for s in g
            )
        ]
        print(
            "slot",
            index,
            "cross-tag candidates",
            len(mask),
            "distinct rows",
            len({e.lines[index] for e in test if e.y}),
        )


def coverage(d):
    src = m.src
    clips = src.check(
        d / "S07",
        ["lead-runs/clips.sha256", "lead-runs/more.sha256"],
        lambda p: p.startswith("S07/"),
    )
    remote = src.check(
        d / "Remote", ["paired-opening.sha256"], lambda p: p.startswith("Remote/")
    )
    groups, paths = src.sheets(remote, False)
    print(
        "unlabelled S07",
        len(clips),
        "longest",
        max(m.sf.info(p).duration for p in clips),
        "S62R",
        len(paths),
        sum(map(len, groups.values())),
    )


def earlier(raw, ends, late, model):
    rows = m.sample("long", raw["S19A"], ends, lead=1)
    train = [e for e in rows if e.date in m.EARLY]
    test = [e for e in rows if e.date not in m.EARLY]
    print("long training", len(train), sum(e.y > 0 for e in train))
    alternative = m.fit(train, lambda v, t: m.features(v, t, lead=1))
    m.evaluate("long", test, alternative, lead=1)
    later = {(e.rec, e.time, frozenset(e.labels)): e for e in late}
    matched = []
    for e in test:
        other = later.get((e.rec, e.time + m.T, frozenset(e.labels)))
        if other is not None:
            matched.append((e, other))
    print(
        "same target times",
        len(matched),
        "switch status changed",
        sum(bool(a.y) != bool(b.y) for a, b in matched),
    )
    m.evaluate("same-long", [a for a, b in matched], alternative, lead=1)
    m.evaluate("same-near", [b for a, b in matched], model)
    if "S04" in raw:
        may = m.sample("May-long", raw["S04"], ends, lead=1)
        m.evaluate("May-long", may, alternative, lead=1)
    x = m.features(late, model[0])
    y = np.array([e.y for e in late])
    budget = sum(1 - m.probs(x @ model[1][1])[:, 0] > model[2][1])
    for name, b in zip(m.NAMES[1:], model[1][1:]):
        p = m.probs(x @ b)
        top = np.argsort(p[:, 0], kind="stable")[:budget]
        print(
            "budget",
            name,
            budget,
            "real",
            sum(y[top] > 0),
            "exact",
            sum(p[top, 1:].argmax(axis=1) + 1 == y[top]),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--coverage", action="store_true")
    args = parser.parse_args()
    raw, ends = m.inputs(args.data, args.coverage)
    rows = m.sample("S19A", raw["S19A"], ends)
    dev = [e for e in rows if e.date in m.EARLY]
    late = [e for e in rows if e.date not in m.EARLY]
    challenge(dev, late)
    model = m.fit(dev)
    examples(late, model, raw["S19A"])
    m.evaluate("no061", late, m.fit([e for e in dev if e.date != "sw061"]))
    m.evaluate("pause", [e for e in late if e.past[0][0] >= 1], model)
    earlier(raw, ends, late, model)
    if args.coverage:
        coverage(args.data)
