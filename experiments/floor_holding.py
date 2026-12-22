"""T-NEW: Does a whale that keeps calling silence the others? See floor-holding-plan.md.

Usage: python3 -I experiments/floor_holding.py PATH/sperm-whale-dialogues.csv [--counts] [--cases]
Needs NumPy. Reads the pinned S01 CSV only; nothing is downloaded or written.
Corrected after review on 2026-12-22. The version frozen with the plan is this file at bf5bcc971;
its score stays in the report beside the corrected one.
--counts prints eligibility counts only, without outcomes.
"""
import argparse
import csv
import math
from bisect import bisect_left
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import median

import numpy as np

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DEV = dict(zip("sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split(),
               "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31".split()))
LATER = "sw091b sw097a sw100b sw115b sw133b sw134a".split()
TESTS = 21  # T-240 plus the twenty hypotheses of this series, all on the same dates
PERMUTATIONS, SEED, RIDGE = 1000, 20261220, 1.0
REC_START = False  # sensitivity: tell the baseline how long the recording has been annotated


def read(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise SystemExit("Expected the pinned S01 dialogue CSV from SOURCES.md")
    recs = defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as f:
        for row, d in enumerate(csv.DictReader(f), 2):
            n = int(d["nClicks"])
            gaps = [float(d[f"ICI{k}"]) for k in range(1, n)]
            start = float(d["TsTo"])
            recs[d["REC"]].append(dict(row=row, rec=d["REC"], tag=d["REC"][:6], role=d["Whale"], n=n,
                                       gaps=gaps, start=start, end=start + sum(gaps), dur=sum(gaps)))
    for calls in recs.values():
        calls.sort(key=lambda c: (c["start"], c["row"]))
    return recs


def valid(c, least=3):
    return c["n"] >= least and all(0 < g <= 1.0 for g in c["gaps"])


def n_class(n):
    return 0 if n <= 3 else 1 if n == 4 else 2 if n == 5 else 3 if n <= 9 else 4


def classes(k):
    return [float(k == j) for j in range(5)]


def tempo(c):
    return math.log(c["dur"] / (c["n"] - 1))


def cv(c):
    g = np.array(c["gaps"])
    return float(g.std() / g.mean())


def slowdown(c):
    return math.log(c["gaps"][-1] / median(c["gaps"][:-1]))


def others_of(calls, c):
    return [o for o in calls if o["role"] != c["role"]]


def busy(calls, c):
    """Another role started during c or is still calling at its end."""
    return any(c["start"] <= o["start"] <= c["end"] or o["start"] < c["end"] < o["end"] for o in others_of(calls, c))


def context(calls, c, at=None):
    """Other-role history and the caller's own recent rate before c, measured at time `at` (default: c's start)."""
    at = c["start"] if at is None else at
    prior = [o["start"] for o in others_of(calls, c) if o["start"] < c["start"]]
    age = min(60.0, at - calls[0]["start"])
    since = min(60.0, at - max(prior)) if prior else age if REC_START else 60.0
    own = sum(1 for o in calls if o["role"] == c["role"] and at - 30 <= o["start"] < c["start"])
    known = [float(bool(prior)), math.log1p(age)] if REC_START else []
    return [math.log1p(since), sum(1 for t in prior if t >= at - 30), own] + known


def other_starts(calls, c, lo, hi):
    return any(lo < o["start"] <= hi for o in others_of(calls, c))


def previous(calls, c, role, within=60.0, before=None):
    before = c["start"] if before is None else before
    prev = [o for o in calls if o["role"] == role and before - within <= o["start"] < before and o is not c]
    return prev[-1] if prev else None


def reply(calls, c, within=10.0):
    """First coda by another role starting after c ends, within `within` seconds."""
    nxt = [o for o in others_of(calls, c) if c["end"] < o["start"] <= c["end"] + within]
    return nxt[0] if nxt else None


def frequencies(recs):
    """Share of each click count per development tag, for leave-own-date-out rarity."""
    per = defaultdict(Counter)
    for calls in recs.values():
        if calls[0]["tag"] in DEV:
            for c in calls:
                per[c["tag"]][c["n"]] += 1

    def freq(tag):
        tot = Counter()
        for t, cnt in per.items():
            if t != tag:
                tot.update(cnt)
        total = sum(tot.values())
        return lambda n: (tot[n] + 1) / (total + 1)
    return freq


# ---------------------------------------------------------------- hypothesis
KIND, DIRECTION, LEAST = 'binary', 1, 3

H = 10.0


def build(calls, freq, counts):
    last = max(c["start"] for c in calls)
    out = []
    for c in calls:
        counts["calls"] += 1
        if not valid(c, LEAST):
            counts["short or invalid gaps"] += 1
            continue
        if busy(calls, c):
            counts["other voice already calling"] += 1
            continue
        if c["end"] + H > last:
            counts["annotation ends too early"] += 1
            continue
        f = cue(calls, c, freq)
        if f is None:
            counts["cue undefined"] += 1
            continue
        followed = any(c["end"] + H < o["start"] <= c["end"] + H + 10 for o in calls)
        out.append(dict(followed=followed, row=c["row"], rec=c["rec"], role=c["role"], clicks=c["n"], tag=c["tag"],
                        k=GROUP(c), f=f,
                        y=float(not other_starts(calls, c, c["end"], c["end"] + H)), base=baseline(calls, c)))
    return out


def without_own(h):
    return h[:2] + h[3:]


def baseline(calls, c):
    return without_own(context(calls, c, c["end"])) + [math.log(c["dur"])] + classes(n_class(c["n"]))


GROUP = lambda c: n_class(c["n"])


def cue(calls, c, freq):
    return float(context(calls, c)[2])


JOIN = lambda raw, cs: raw  # caller part of the cue + recipient history -> cue


# ---------------------------------------------------------------- models


def standardize(X, ref):
    mu, sd = ref.mean(0), ref.std(0)
    sd[sd == 0] = 1
    return np.column_stack([np.ones(len(X)), (X - mu) / sd]), sd


def fit(X, y):
    Z, sd = standardize(X, X)
    pen = np.full(Z.shape[1], RIDGE)
    pen[0] = 0
    if KIND == "binary":
        w = np.zeros(Z.shape[1])
        for _ in range(60):
            p = 1 / (1 + np.exp(-Z @ w))
            H = Z.T @ (Z * (p * (1 - p))[:, None]) + np.diag(pen)
            step = np.linalg.solve(H, Z.T @ (y - p) - pen * w)
            w += step
            if np.abs(step).max() < 1e-10:
                break
        link = lambda v: 1 / (1 + np.exp(-v))
    else:
        w = np.linalg.solve(Z.T @ Z + np.diag(pen), Z.T @ y)
        link = lambda v: v
    return (lambda Xn: link(standardize(Xn, X)[0] @ w)), w[1:] / sd


def table(rows, test):
    """Multiclass: smoothed transition tables. Baseline uses the recipient's last class only."""
    base = defaultdict(lambda: np.ones(5))
    joint = defaultdict(lambda: np.zeros(5))
    for b, f, y in rows:
        base[b][y] += 1
        joint[(b, f)][y] += 1

    def predict(b, f):
        pb = base[b] / base[b].sum()
        if not test:
            return pb
        j = joint[(b, f)]
        return (j + 5 * pb) / (j.sum() + 5)
    return predict


def cue_values(cs, order=None):
    """The cue of each case. `order` reassigns the caller's part and leaves the recipient's history in place."""
    raw = np.array([c["f"] for c in cs], dtype=float)
    return JOIN(raw if order is None else raw[order], cs)


def losses(cs, train, test, f=None):
    """Per-case loss on `test` after fitting on `train`: baseline if f is None, else baseline plus cue."""
    if KIND == "multiclass":
        g = np.zeros(len(cs), dtype=int) if f is None else f.astype(int)
        pr = table([(cs[i]["base"][0], g[i], cs[i]["y"]) for i in train], f is not None)
        return np.array([((pr(cs[i]["base"][0], g[i]) - np.eye(5)[cs[i]["y"]]) ** 2).sum() for i in test])
    X = np.array([c["base"] for c in cs])
    if f is not None:
        X = np.column_stack([X, f])
    y = np.array([c["y"] for c in cs], dtype=float)
    return (fit(X[train], y[train])[0](X[test]) - y[test]) ** 2


def folds(views):
    """One fold per development date: cases, split and baseline losses. views[t] holds the cases used when t is held out."""
    out = {}
    for t, cs in views.items():
        tag = np.array([c["tag"] for c in cs])
        tr, te = np.flatnonzero(tag != t), np.flatnonzero(tag == t)
        if len(te):
            out[t] = (cs, tr, te, losses(cs, tr, te))
    return out


def lodo(fs, order=None):
    return {t: (b.mean(), losses(cs, tr, te, cue_values(cs, order)).mean(), len(te), outcome_sum(cs, te))
            for t, (cs, tr, te, b) in fs.items()}


def outcome_sum(cs, idx):
    ys = [cs[i]["y"] for i in idx]
    return f"{np.mean(ys):.3f}" if KIND != "binary" else f"{int(sum(ys))}"


def shuffle(cs, rng):
    """Permute the caller's cue within date and stratum."""
    order, groups = np.arange(len(cs)), defaultdict(list)
    for i, c in enumerate(cs):
        groups[(c["tag"], c["k"])].append(i)
    for idx in groups.values():
        order[idx] = rng.permutation(idx)
    return order


def rotate(cs, rng):
    """Shift each caller's cue sequence within its recording, so serial dependence, recording and role are kept."""
    order, groups = np.arange(len(cs)), defaultdict(list)
    for i, c in enumerate(cs):
        groups[(c["rec"], c["role"])].append(i)
    for idx in groups.values():
        order[idx] = np.roll(idx, rng.integers(len(idx)))
    return order


def mean_gain(res):
    return float(np.mean([b - a for b, a, _, _ in res.values()]))


def report(name, res):
    print(f"\n{name}\n{'tag':8}{'date':>12}{'cases':>7}{'outcome':>9}{'baseline':>10}{'with cue':>10}{'gain':>10}")
    for t, (b, a, n, k) in res.items():
        print(f"{t:8}{DEV.get(t, 'later'):>12}{n:>7}{k:>9}{b:>10.5f}{a:>10.5f}{b - a:>+10.5f}")
    g = [b - a for b, a, _, _ in res.values()]
    print(f"equal-date gain {np.mean(g):+.5f}; positive on {sum(x > 0 for x in g)}/{len(g)} dates")
    return float(np.mean(g)), g


def coefficient(cs):
    if KIND == "multiclass":
        return float("nan")
    A = np.column_stack([np.array([c["base"] for c in cs]), cue_values(cs)])
    return float(fit(A, np.array([c["y"] for c in cs], dtype=float))[1][-1])


def null_p(fs, cs, gain, draw, seed=SEED):
    rng = np.random.default_rng(seed)
    null = np.array([mean_gain(lodo(fs, draw(cs, rng))) for _ in range(PERMUTATIONS)])
    return (1 + int((null >= gain).sum())) / (PERMUTATIONS + 1), null


def variant(name, views, cs):
    """One sensitivity line: same rule on changed cases or baseline."""
    fs = folds(views)
    res = lodo(fs)
    g = [b - a for b, a, _, _ in res.values()]
    p = null_p(fs, cs, np.mean(g), shuffle)[0]
    print(f"sensitivity, {name}: {len(cs)} cases, gain {np.mean(g):+.5f} on {sum(x > 0 for x in g)}/{len(g)} dates, "
          f"coefficient {coefficient(cs):+.4f}, shuffle p = {p:.4f}")


def examples(fs):
    """Held-out cases where adding the cue hurt and helped the forecast most, at most one per date."""
    rows = []
    for t, (cs, tr, te, b) in fs.items():
        new = losses(cs, tr, te, cue_values(cs))
        f = cue_values(cs)
        rows += [(float(b[j] - new[j]), t, cs[i], float(f[i]), float(b[j]), float(new[j])) for j, i in enumerate(te)]
    for label, sign in (("hurt", 1), ("helped", -1)):
        used = set()
        for d, t, c, f, old, new in sorted(rows, key=lambda r: sign * r[0]):
            if t not in used and len(used) < 3:
                used.add(t)
                print(f"example, cue {label}: row {c['row']} ({t}, role {c['role']}, {c['clicks']} clicks) "
                      f"cue {f:+.3f}, outcome {c['y']:.3f}, loss {old:.4f} to {new:.4f}, change {-d:+.4f}")


# ---------------------------------------------------------------- transfer to three new dates (added in a later frozen plan)
S19A = ("S88A/dswp-2014-2016-retagged-maor-2025.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
MAY_SKIP = {"sw140b_Coda_27", "sw143a_Coda_8"}  # disputed in earlier PRs
NEW_DATES = {"sw103a": "2016-04-12", "sw140b": "2018-05-20", "sw143a": "2018-05-23"}
TRANSFER_TESTS = 4


def new_recordings(root, counts):
    """sw103a from the Assayag retagged table; May 2018 worksheets with focal labels (sw140a is an alternate view)."""
    path = root / S19A[0]
    if sha256(path.read_bytes()).hexdigest() != S19A[1]:
        raise SystemExit("Expected the pinned S19A table from SOURCES.md")
    recs = defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as f:
        for row, d in enumerate(csv.DictReader(f), 2):
            if d["Tag"] != "sw103a":
                continue
            n = int(float(d["nClicks"]))
            gaps = [float(d[f"ICI{k}"]) for k in range(1, n)]
            s = float(d["TsTo"])
            recs[d["REC"]].append(dict(row=row, rec=d["REC"], tag="sw103a", role=d["Whale"], n=n, gaps=gaps,
                                       start=s, end=s + sum(gaps), dur=sum(gaps)))
    import xlrd
    hashes = dict(tuple(reversed(line.split())) for line in (Path(__file__).resolve().parent / "inputs.sha256").read_text().splitlines())
    for name in sorted(k for k in hashes if k.startswith("S04/sw14")):
        p = root / name
        if sha256(p.read_bytes()).hexdigest() != hashes[name]:
            raise SystemExit(f"Input differs from pinned version: {name}")
        if p.stem in MAY_SKIP or p.name.startswith("sw140a"):
            counts["May files set aside (disputed or alternate view)"] += 1
            continue
        sh = xlrd.open_workbook(str(p)).sheet_by_index(0)
        if not set(sh.col_values(1, 1)) <= {0, 1}:
            counts["May files without focal labels"] += 1
            continue
        for i in range(1, sh.nrows):
            t = [float(v) for v in sh.row_values(i)[4:] if v != ""]
            gaps = [b - a for a, b in zip(t, t[1:])]
            recs[p.stem].append(dict(row=i + 1, rec=p.stem, tag=p.name[:6], role=str(int(sh.cell_value(i, 1))), n=len(t),
                                     gaps=gaps, start=t[0], end=t[-1], dur=t[-1] - t[0]))
    for calls in recs.values():
        calls.sort(key=lambda c: (c["start"], c["row"]))
    return recs


def transfer(a, recs, freq):
    """Fit the frozen rule on the seven development dates, score the three new dates once."""
    counts = Counter()
    dev = []
    for rec, calls in sorted(recs.items()):
        if rec[:6] in DEV:
            dev += build(calls, freq(rec[:6]), Counter())
    new = []
    for rec, calls in sorted(new_recordings(a.transfer, counts).items()):
        new += build(calls, freq("new"), counts)
    counts["eligible"] = len(new)
    print(f"transfer counts: {dict(sorted(counts.items()))}")
    for t in NEW_DATES:
        print(f"  {t} {NEW_DATES[t]}: {sum(c['tag'] == t for c in new)} cases")
    B = np.array([c["base"] for c in dev])
    A = np.column_stack([B, [c["f"] for c in dev]])
    y = np.array([c["y"] for c in dev], dtype=float)
    fb, fa = fit(B, y), fit(A, y)
    print(f"frozen coefficient on the cue from development dates: {fa[1][-1]:+.4f}")
    tags = np.array([c["tag"] for c in new])
    Bn = np.array([c["base"] for c in new])
    fn = np.array([c["f"] for c in new], dtype=float)
    pb = fb[0](Bn)
    rng = np.random.default_rng(SEED + 3)
    scored = [t for t in NEW_DATES if (tags == t).sum() >= 5]

    def gains(yy, f):
        pa = fa[0](np.column_stack([Bn, f]))
        return {t: (np.mean((pb[tags == t] - yy[tags == t]) ** 2), np.mean((pa[tags == t] - yy[tags == t]) ** 2))
                for t in scored}

    resid_b = y - fb[0](B)
    resid = y - fa[0](A)

    def draw(model):
        mu = pb if model == "base" else fa[0](np.column_stack([Bn, fn]))
        if KIND == "binary":
            return (rng.random(len(new)) < mu).astype(float)
        return mu + rng.choice(resid_b if model == "base" else resid, len(new))

    def mean_gain(yy, f=fn):
        g = gains(yy, f)
        return g, float(np.mean([b - x for b, x in g.values()]))

    # Null: outcomes drawn from the frozen baseline fit, so the cue carries no information.
    null = np.array([mean_gain(draw("base"))[1] for _ in range(1000)])

    def rule(yy):
        g, mean = mean_gain(yy)
        p = (1 + int((null >= mean).sum())) / (len(null) + 1)
        pos = sum(b - x > 0 for b, x in g.values())
        ok = mean > 0 and pos >= min(2, len(scored)) and p <= 0.05 / TRANSFER_TESTS
        return g, mean, p, pos, "SUPPORT" if ok else "FAIL" if mean <= 0 else "INCONCLUSIVE"

    # Planned power, from features only: draw outcomes as if the development fit were true.
    for label, model in (("no effect (baseline fit true)", "base"), ("development effect true", "test")):
        hits = Counter()
        for _ in range(100):
            hits[rule(draw(model))[4]] += 1
        print(f"power: {label}: {dict(hits)} of 100 simulated transfers")
    if a.power_only:
        return
    yn = np.array([c["y"] for c in new], dtype=float)
    g, mean, p, pos, verdict = rule(yn)
    print(f"\n{'tag':8}{'date':>12}{'cases':>7}{'outcome':>9}{'baseline':>10}{'with cue':>10}{'gain':>10}")
    for t, (b, x) in g.items():
        m = tags == t
        print(f"{t:8}{NEW_DATES[t]:>12}{int(m.sum()):>7}{outcome_sum(new, np.flatnonzero(m)):>9}{b:>10.5f}{x:>10.5f}{b - x:>+10.5f}")
    print(f"transfer equal-date gain {mean:+.5f}; positive on {pos}/{len(g)} dates; p against no-effect simulations = {p:.4f} "
          f"(threshold {0.05 / TRANSFER_TESTS:.4f}); verdict: {verdict}")
    # Post hoc, added after scoring: the null above borrows development residuals, whose scale can differ on new
    # dates. Here the new dates' own baseline residuals are permuted within date against the fixed cue term.
    r, d = yn - pb, fa[0](np.column_stack([Bn, fn])) - pb
    obs = np.mean([np.mean(2 * d[tags == t] * r[tags == t] - d[tags == t] ** 2) for t in scored])
    perm = []
    for _ in range(1000):
        rp = r.copy()
        for t in scored:
            m = np.flatnonzero(tags == t)
            rp[m] = rng.permutation(rp[m])
        perm.append(np.mean([np.mean(2 * d[tags == t] * rp[tags == t] - d[tags == t] ** 2) for t in scored]))
    print(f"post hoc residual permutation: gain {obs:+.5f}, p = {(1 + sum(x >= obs for x in perm)) / 1001:.4f}; "
          f"relative gain {100 * mean / np.mean([b for b, _ in g.values()]):.2f}% of baseline error")
    # Withdrawn after review: several cases can share one later start, and both nulls and the power draws ignore that.
    print("both p-values, the verdict and the power are not calibrated: cases that share a later start are treated as independent")


def collect(recs, tags, freq, counts):
    cs = []
    for rec, calls in sorted(recs.items()):
        if rec[:6] in tags:
            cs += build(calls, freq(rec[:6]), counts)
    counts["eligible"] = len(cs)
    return cs


def views_of(recs, freq, dev):
    return dict.fromkeys(DEV, dev)


def main():
    global REC_START
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", type=Path)
    ap.add_argument("--counts", action="store_true")
    ap.add_argument("--cases", action="store_true")
    ap.add_argument("--transfer", type=Path, metavar="ROOT", help="score the rule on three new dates under ROOT")
    ap.add_argument("--power-only", action="store_true", help="with --transfer: planned power from features only")
    ap.add_argument("--rec-start", action="store_true", help="with --transfer: baseline knows when the marks began")
    a = ap.parse_args()
    recs = read(a.csv)
    freq = frequencies(recs)
    REC_START = a.rec_start
    if a.transfer:
        return transfer(a, recs, freq)
    counts = {"development": Counter(), "later": Counter()}
    dev = collect(recs, DEV, freq, counts["development"])
    later = collect(recs, LATER, freq, counts["later"])
    for name, n in counts.items():
        print(f"{name} counts: {dict(sorted(n.items()))}")
    if a.counts:
        return
    fs = folds(views_of(recs, freq, dev))
    gain, per = report("Leave one development date out", lodo(fs))
    drops = [np.mean(per[:i] + per[i + 1:]) for i in range(len(per))]
    print(f"drop-each-date equal-date gain: {min(drops):+.5f} to {max(drops):+.5f}")
    coef = coefficient(dev)
    print(f"pooled coefficient on the cue (expected sign {DIRECTION:+d}): {coef:+.4f}")
    p, null = null_p(fs, dev, gain, shuffle)
    print(f"shuffled cue: median gain {np.median(null):+.5f}, 95th pct {np.quantile(null, .95):+.5f}; "
          f"p = {p:.4f} (Bonferroni threshold {0.05 / TESTS:.4f})")
    pr, null = null_p(fs, dev, gain, rotate)
    print(f"cue rotated within recording and caller: median gain {np.median(null):+.5f}, "
          f"95th pct {np.quantile(null, .95):+.5f}; p = {pr:.4f}")
    sign_ok = KIND == "multiclass" or coef * DIRECTION > 0
    if gain > 0 and sum(x > 0 for x in per) >= 5 and sign_ok and max(p, pr) <= 0.05 / TESTS:
        verdict = "SUPPORT"
    elif gain <= 0 or not sign_ok:
        verdict = "FAIL"
    else:
        verdict = "INCONCLUSIVE"
    print(f"verdict: {verdict}")
    examples(fs)
    cs = [c for c in dev if c["followed"]]
    variant("only windows with another mark in the following 10 s", dict.fromkeys(DEV, cs), cs)
    if KIND != "multiclass":
        REC_START = True
        cs = collect(recs, DEV, freq, Counter())
        variant("baseline knows when the recording's marks began", views_of(recs, freq, cs), cs)
        REC_START = False
    res = {}
    for t in LATER:
        te = [c for c in later if c["tag"] == t]
        if te:
            both, n = dev + te, len(dev)
            idx, new = np.arange(n), np.arange(n, n + len(te))
            res[t] = (losses(both, idx, new).mean(), losses(both, idx, new, cue_values(both)).mean(),
                      len(te), outcome_sum(te, range(len(te))))
    report("Development rule on later dates", res)
    if a.cases:
        print("\nrow,tag,cue,outcome")
        for c, f in zip(dev + later, cue_values(dev + later)):
            print(f"{c['row']},{c['tag']},{f:.4f},{c['y']}")


if __name__ == "__main__":
    main()
