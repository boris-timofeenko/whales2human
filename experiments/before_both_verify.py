"""Independent S19A audit for #1390. No imports from the forecasting code."""

from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
import json
from math import exp, log1p
from pathlib import Path
from statistics import median
import sys
import numpy as np

if not __debug__:
    raise RuntimeError("Run without -O")

D = 10**7
DEV = {106, 114, 119, 61, 78, 85, 90}


def read(root):
    paths = {}
    for manifest in ("inputs", "audience-identity"):
        for line in (
            Path(__file__).with_name(manifest + ".sha256").read_text().splitlines()
        ):
            h, k = line.split()
            if k == "S01/sperm-whale-dialogues.csv" or k.startswith("S19A/"):
                p = root / k
                assert sha256(p.read_bytes()).hexdigest() == h
                paths[k[:3]] = p
    with paths["S01"].open(encoding="utf-8-sig", newline="") as s:
        part = [
            (Decimal(r["TsTo"]), r["REC"][6:9])
            for r in csv.DictReader(s)
            if r["REC"].startswith("sw061b")
        ]
    groups = defaultdict(list)
    with paths["S19"].open(encoding="utf-8-sig", newline="") as s:
        for i, r in enumerate(csv.DictReader(s), 2):
            t = Decimal(r["TsTo"])
            rec = r["REC"]
            if rec == "sw061b00":
                (key,) = {k for u, k in part if abs(u - t) <= Decimal(".0001")}
                rec += "-" + key
            g = [Decimal(r.get(f"ICI{j}") or 0) for j in range(1, int(r["nClicks"]))]
            duration = Decimal(r["Duration"])
            ok = min(g, default=0) > 0 and abs(sum(g) - duration) <= Decimal(".0005")
            groups[rec].append(
                (round(t * D), r["Whale"], i, ok, round((t + duration) * D))
            )
    return groups


def reconstruct(groups, extra=0):
    # For issuance, create a stream of starts only. Every start goes
    # to its next 15 whole seconds, never to its own tick.
    out = {}
    issued = 0
    for rec, rows in groups.items():
        limit = max(v[-1] for v in rows)
        history = defaultdict(list)
        for t, w, *_ in sorted(rows):
            for tick in range(t // D + 1, min(t // D + 15, limit // D) + 1):
                history[tick * D].append((t, w))
        for tick, seen in sorted(history.items()):
            num = Counter(w for t, w in seen)
            if (
                len(num) != 2
                or min(num.values()) < 2
                or len(set(t for t, w in seen)) < len(seen)
            ):
                continue
            issued += 1
            if tick + (extra + 2.25) * D > limit:
                continue
            window = sorted(
                r for r in rows if tick - 15 * D <= r[0] < tick + (extra + 2.25) * D
            )
            if not all(r[3] for r in window) or len({r[0] for r in window}) < len(
                window
            ):
                continue
            a = seen[-1][1]
            (b,) = set(num) - {a}
            past = [[(tick - t) / D, int(w == b)] for t, w in reversed(seen)]
            future = [(t - tick, w, i) for t, w, i, _, _ in window if t >= tick][:2]
            code = 0
            if len(future) == 2:
                (u, w, _), (v, z, _) = future
                lead = u - extra * D
                if (
                    D // 4 <= lead < 5 * D // 4
                    and D // 20 <= v - u < D
                    and {w, z} == {a, b}
                ):
                    code = (
                        1
                        + int(z == b) * 4
                        + sum(v >= (extra + q) * D for q in (0.75, 1.25, 1.75))
                    )
            out[rec, tick] = ([a, b], past, code, [i for t, w, i in future])
    print("extra", extra, "issued", issued, "scored", len(out))
    return out


def design(past, typical):
    def rhythm(j):
        a = [s for s, i in past if i == j]
        gaps = [a[k + 1] - a[k] for k in range(min(3, len(a) - 1))]
        return a[0], len(a), median(gaps), gaps[0]

    history = [rhythm(i) for i in [0, 1]]
    pooled = [
        log1p(v)
        for v in (
            past[0][0],
            past[1][0] - past[0][0],
            sum(s < 1 for s, i in past),
            sum(s < 5 for s, i in past),
            len(past),
        )
    ]
    out = []
    for second in (0, 1):
        a, b = history[1 - second], history[second]
        attrs = [log1p(x) for pair in zip(a, b) for x in pair] + [
            log1p(past[1][1] == 0)
        ]
        bins = defaultdict(list)
        joint = (a[2] + b[2]) / 2
        for first in range(3, 13):
            for later in range(first + 1, first + 10):
                early = a[0] + first / 10
                late = b[0] + later / 10

                def bell(delta):
                    return exp(-0.5 * (delta / 0.5) ** 2)

                def project(x, y):
                    return bell(early - x) * bell(late - y)

                bins[(2 * later - 5) // 10].append(
                    [
                        bell(early - a[2]),
                        bell(late - b[2]),
                        project(a[2], b[2]),
                        bell(early - a[3]),
                        bell(late - b[3]),
                        project((a[2] + typical) / 2, (b[2] + typical) / 2),
                        project(joint, joint),
                    ]
                )
        for k in range(4):
            out.append(
                [int(i == len(out)) for i in range(8)]
                + pooled
                + [v * k / 3 for v in pooled]
                + attrs
                + list(np.mean(bins[k], axis=0))
            )
    return out


def verify(root, path):
    raw = read(root)
    cases = reconstruct(raw)
    for extra in (0, 1):
        more = reconstruct(raw, extra) if extra else cases
        for split in (True, False):
            labels = [
                v[2] for (r, t), v in more.items() if (int(r[2:5]) in DEV) == split
            ]
            print("dev" if split else "later", len(labels), sum(y > 0 for y in labels))
    meta, *obs = map(json.loads, path.read_text().splitlines())
    train = [key for key in cases if int(key[0][2:5]) in DEV]
    test = [(e["rec"], e["time"]) for e in obs]
    assert set(test) == set(cases) - set(train) and len(test) == len(set(test))
    for k, e in zip(test, obs):
        assert cases[k] == (e["labels"], e["past"], e["y"], e["lines"])
    med = []
    for k in train:
        for j in (0, 1):
            t = [a for a, r in cases[k][1] if r == j]
            med.append(median(np.diff(t[:4])))
    typical = median(med)
    assert abs(meta["typical"] - typical) < 1e-10
    X = np.array([design(cases[k][1], typical) for k in train + test])
    y = np.array([cases[k][2] for k in train + test])
    n = len(train)
    target = np.eye(9)[y]
    saved = np.array([e["p"] for e in obs])
    days = np.array([r[:5] for r, t in test])
    cols = [[], list(range(18)), list(range(32)), list(range(33)), [*range(32), 33]]
    for j, b in enumerate(meta["beta"]):
        z = np.exp(np.column_stack([np.zeros(len(y)), np.einsum("ntf,f->nt", X, b)]))
        p = z / z.sum(axis=1, keepdims=True)
        if j == 0:
            assert np.max(abs(p - target[:n].mean(axis=0))) < 1e-12
            grad = 0
        else:
            assert all(b[k] == 0 for k in set(range(34)) - set(cols[j]))
            # First-order conditions of the convex penalized likelihood.
            g = np.tensordot(p[:n, 1:] - target[:n, 1:], X[:n], axes=([0, 1], [0, 1]))
            g[8:] += 2 * np.array(b[8:])
            if j in (3, 4):
                last = cols[j][-1]
                assert b[last] >= 0
                if b[last] == 0:
                    g[last] = min(0, g[last])
            grad = max(abs(g[cols[j]]))
        cut = np.percentile(1 - p[:n, 0], 90)
        diff = np.max(abs(saved[:, j] - p[n:]))
        alarm = 1 - p[n:, 0] > cut
        actual = y[n:]
        switch = actual > 0
        choice = p[n:, 1:].argmax(axis=1) + 1
        when = p[n:, 1:5] + p[n:, 5:]
        when /= when.sum(axis=1, keepdims=True)
        error = np.linalg.norm(p[n:] - target[n:], axis=1) ** 2
        time = np.linalg.norm(when - np.eye(4)[(actual - 1) % 4], axis=1) ** 2
        loss = np.mean([error[days == d].mean() for d in set(days)])
        cond = np.mean([time[(days == d) & switch].mean() for d in set(days)])
        print(
            j,
            "gradient %.3g delta %.3g scores %.8f %.8f" % (grad, diff, loss, cond),
            "alarms false exact",
            sum(alarm),
            sum(alarm & ~switch),
            sum(alarm & (choice == actual)),
        )
        assert grad < 0.001 and diff < 1e-10 and abs(cut - meta["cuts"][j]) < 1e-10
        assert np.array_equal(alarm, 1 - saved[:, j, 0] > meta["cuts"][j])


if __name__ == "__main__":
    verify(Path(sys.argv[1]), Path(sys.argv[2]))
