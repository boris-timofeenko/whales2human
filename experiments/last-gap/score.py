"""What sets the last gap of a call? See plan.md.

Usage: python3 -I experiments/last-gap/score.py S02.csv S782M.csv S19A.csv --shuffled | --real
Needs NumPy, SciPy and pandas.
"""
import collections
import hashlib
import pathlib
import sys

import numpy as np
import pandas as pd
import scipy.stats

SHA = ["96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
       "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
       "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"]


class Group:
    """Calls of one place, date, clan, type and click count, in catalogue order."""

    def __init__(self, sea, stratum, date, x, number):
        order = np.argsort(number, kind="stable")
        self.sea, self.stratum, self.date, self.x, self.number = sea, stratum, date, x[order], number[order]
        self.opening = np.log(self.x[:, :-1].mean(1))
        self.last = np.log(self.x[:, -1])


def read(paths):
    for path, digest in zip(paths, SHA):
        if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() != digest:
            sys.exit(f"unexpected version of {path}")
    a, b = (pd.read_csv(p, low_memory=False) for p in paths[:2])
    a = a[a.date.str.len() == 10].assign(clan=a.clan_name, kind=a.coda_type, number=pd.to_numeric(a.coda_number, errors="coerce"))
    b = b[b.codacontam == "clean"].assign(clan=b.dialectname, kind=b.codatype, number=b.codanum)
    out = []
    for sea, d in (("Pacific", a), ("Mediterranean", b)):
        for (place, clan, kind, n, date), g in d.groupby(["loc", "clan", "kind", "nclicks", "date"], dropna=False):
            if not 4 <= n <= 10:
                continue
            x = 1000 * g[[f"ICI{k}" for k in range(1, int(n))]].to_numpy(float)
            good = np.isfinite(x).all(1) & (x > 0).all(1) & g.number.notna().to_numpy()
            x, number = x[good], g.number.to_numpy(float)[good]
            if len(x):
                good = (np.abs(x / np.median(x, 0) - 1) <= .5).all(1)
                x, number = x[good], number[good]
            if len(x) < 8 or not (x.std(0) > 0).all():
                continue
            m = x.mean(0)
            if m[:-1].max() < 1.3 * m[:-1].min() and m[-1] > 1.3 * np.median(m[:-1]):
                out.append(Group(sea, (place, clan, kind, int(n)), (place, date), x, number))
    return out


def flip(v, rng, k=20000):
    v = np.asarray(v)
    return (1 + np.sum(np.abs(rng.choice([-1, 1], (k, len(v))) @ v) >= abs(v.sum()) - 1e-15)) / (k + 1)


def by_date(rows):
    """Mean of values over the groups of a date, weighted by calls."""
    top, size = {}, collections.Counter()
    for date, n, v in rows:
        top[date] = top.get(date, 0) + n * np.asarray(v, float)
        size[date] += n
    return np.array([top[d] / size[d] for d in size])


def show(name, v, rng):
    half = scipy.stats.t.ppf(.975, len(v) - 1) * v.std(ddof=1) / len(v) ** .5
    return f"{name} {v.mean():+.3f} ({v.mean() - half:+.3f} to {v.mean() + half:+.3f})  p {flip(v, rng):.4f}  dates {len(v)}"


def loose(groups):
    """Likeness of opening gaps to each other and of the last gap to them."""
    rows = []
    for g in groups:
        c = np.corrcoef(g.x.T)
        k = len(c) - 1
        rows.append((g.date, len(g.x), [c[:k, :k][np.triu_indices(k, 1)].mean(), c[:k, k].mean()]))
    return by_date(rows)


def endings(groups):
    """Ending of every call: ln(last) minus the stratum's within-date slope times centered Opening."""
    top, size = collections.Counter(), collections.Counter()
    for g in groups:
        o = g.opening - g.opening.mean()
        top[g.stratum] += o @ g.last
        size[g.stratum] += o @ o
    return {id(g): g.last - top[g.stratum] / size[g.stratum] * g.opening for g in groups}


def share(groups, value):
    """Variance between dates over total, one-way analysis inside strata with 3 or more dates."""
    strata = collections.defaultdict(list)
    for g in groups:
        strata[g.stratum].append(value[id(g)])
    between = within = weight = 0
    for v in strata.values():
        if len(v) < 3:
            continue
        n = np.array([len(a) for a in v])
        mean = np.concatenate(v).mean()
        inside = sum(((a - a.mean()) ** 2).sum() for a in v) / (n.sum() - len(v))
        outside = sum(len(a) * (a.mean() - mean) ** 2 for a in v) / (len(v) - 1)
        typical = (n.sum() - (n ** 2).sum() / n.sum()) / (len(v) - 1)
        between += n.sum() * (outside - inside) / typical
        within += n.sum() * inside
        weight += n.sum()
    return between / (between + within), between / weight, within / weight


def carry(groups, value):
    """Per date: correlation of calls 1 or 2 numbers apart minus that of calls 10 or more apart."""
    rows = []
    for g in groups:
        z = value[id(g)]
        z = (z - z.mean()) / z.std()
        gap = np.abs(g.number[:, None] - g.number)
        near, far = np.triu((gap >= 1) & (gap <= 2)), np.triu(gap >= 10)
        if near.sum() >= 3 and far.sum() >= 3:
            p = np.outer(z, z)
            rows.append((g.date, len(z), [p[near].mean(), p[far].mean()]))
    v = by_date(rows)
    return v


def disputed(d):
    """Rows of one coda credited to the wearers of two tags on one date: same clicks, one clock offset."""
    own = d[(d.Tag != "sw133b") & (d.Focal == 1)]
    gaps, skip = own[[f"ICI{k}" for k in range(1, 41)]].fillna(0), set()
    for _, g in own.groupby(own.Tag.str[:-1]):
        tags = sorted(g.Tag.unique())
        for i, one in enumerate(tags):
            for two in tags[i + 1:]:
                a, b = g.index[g.Tag == one], g.index[g.Tag == two]
                r, c = np.nonzero(np.abs(gaps.loc[a].values[:, None] - gaps.loc[b].values).max(2) < .002)
                if len(r):
                    lag = d.TsTo[a[r]].values - d.TsTo[b[c]].values
                    ok = np.abs(lag - np.median(lag)) < 1
                    skip |= set(a[r[ok]]) | set(b[c[ok]])
    return sorted(skip)


def dominica(path):
    d = pd.read_csv(path)
    d = d.drop(index=disputed(d))
    d = d[(d.Tag != "sw133b") & d.Focal.notna() & d.nClicks.between(4, 10)]
    return d[~d.guy_coda_type.astype(str).str.endswith("i")]


def marking(path):
    """Error in ms of last and earlier gaps, from calls marked on two tags, paired by clock and click count."""
    d = pd.read_csv(path)
    d = d[d.nClicks.between(4, 10)]
    gaps, last, first = [f"ICI{k}" for k in range(1, 10)], [], []
    for _, g in d.groupby(d.Tag.str[:-1]):
        tags = sorted(g.Tag.unique())
        for i, one in enumerate(tags):
            for two in tags[i + 1:]:
                a, b = g[g.Tag == one], g[g.Tag == two]
                x, y = a[gaps].fillna(0).values, b[gaps].fillna(0).values
                lag = a.TsTo.values[:, None] - b.TsTo.values
                same = a.nClicks.values[:, None] == b.nClicks.values
                close = same & (np.abs(x[:, None] - y).max(2) < .002)
                if close.sum() < 5:
                    continue
                for r, c in zip(*np.nonzero(same & (np.abs(lag - np.median(lag[close])) < .3))):
                    k = int(a.nClicks.values[r]) - 1
                    e = 1000 * (x[r, :k] - y[c, :k]) / np.sqrt(2)
                    last.append(e[-1])
                    first.extend(e[:-1])
    return np.array(last), np.array(first)


def callers(path, rng):
    """L5: likeness of Ending for next calls within 10 s, by the same and by another local caller."""
    d = dominica(path)
    print(f"disputed rows left out {len(disputed(pd.read_csv(path)))}")
    d = d.assign(day=d.Tag.str[:-1])
    keep = d.groupby(["day", "Tag"]).size().reset_index(name="n").sort_values("n").groupby("day").tail(1).Tag
    d = d[d.Tag.isin(keep)].copy()
    d["kind"] = d.guy_coda_type.astype(str)
    d["ending"] = np.nan
    for (_tag, _kind, n), g in d.groupby(["Tag", "kind", "nClicks"]):
        x = 1000 * g[[f"ICI{k}" for k in range(1, int(n))]].to_numpy(float)
        ok = (x > 0).all(1) & (np.abs(x / np.median(x, 0) - 1) <= .5).all(1)
        if ok.sum() >= 8:
            o, l = np.log(x[ok, :-1].mean(1)), np.log(x[ok, -1])
            o = o - o.mean()
            e = l - l.mean() - (o @ l) / (o @ o) * o
            d.loc[g.index[ok], "ending"] = e / e.std()
    d = d.dropna(subset=["ending"]).sort_values(["Tag", "TsTo"])
    rows = collections.defaultdict(lambda: ([], []))
    for _, g in d.groupby(["Tag", "REC"]):
        t, end, who, e, tag = g.TsTo.values, (g.TsTo + g.Duration).values, g.Whale.values, g.ending.values, g.Tag.values
        for i in range(len(g) - 1):
            if 0 < t[i + 1] - t[i] and t[i + 1] - end[i] <= 10:
                rows[tag[i]][int(who[i + 1] != who[i])].append(e[i] * e[i + 1])
    use = {k: v for k, v in rows.items() if min(map(len, v)) >= 5}
    v = np.array([[np.mean(a), np.mean(b)] for a, b in use.values()])
    print(f"L5 Dominica  same caller {v[:, 0].mean():+.3f}  other caller {v[:, 1].mean():+.3f}  pairs {sum(len(a) for a, _ in use.values())} and {sum(len(b) for _, b in use.values())}")
    print("   ", show("same", v[:, 0], rng), ";", show("other", v[:, 1], rng), ";", show("difference", v[:, 0] - v[:, 1], rng))


def shuffled(groups):
    rng = np.random.default_rng(1)
    for sea in ("Pacific", "Mediterranean"):
        use = [g for g in groups if g.sea == sea]
        value = endings(use)
        hits, shares = [], []
        for _ in range(200):
            v = carry(use, {k: rng.permutation(a) for k, a in value.items()})
            hits.append(flip(v[:, 0] - v[:, 1], rng, 1000) < .05)
            fake = {}
            strata = collections.defaultdict(list)
            for g in use:
                strata[g.stratum].append(g)
            for gs in strata.values():
                pool, at = rng.permutation(np.concatenate([value[id(g)] for g in gs])), 0
                for g in gs:
                    fake[id(g)] = pool[at:at + len(g.x)]
                    at += len(g.x)
            shares.append(share(use, fake)[0])
        print(f"{sea}: L4 passes in {np.mean(hits):.3f} of shuffled sets, date share averages {np.mean(shares):+.4f}, dates {len({g.date for g in use})} groups {len(use)} calls {sum(len(g.x) for g in use)}")


def real(groups, path):
    rng = np.random.default_rng(2)
    last, first = marking(path)
    trim = lambda e: np.sqrt(np.mean(e[np.abs(e) <= np.quantile(np.abs(e), .95)] ** 2))
    print(f"L2 marking error, ms: last gap {np.sqrt(np.mean(last ** 2)):.1f} (middle 95% {trim(last):.1f}), earlier gaps {np.sqrt(np.mean(first ** 2)):.1f} ({trim(first):.1f}), calls {len(last)}")
    for sea in ("Mediterranean", "Pacific"):
        every = [g for g in groups if g.sea == sea]
        for name, use in (("4 clicks", [g for g in every if g.x.shape[1] == 3]), ("5 to 10 clicks", [g for g in every if g.x.shape[1] > 3])):
            if len({g.date for g in use}) >= 5:
                v = loose(use)
                print(f"L1 {sea}, {name}: opening gaps {v[:, 0].mean():.3f}, last gap with them {v[:, 1].mean():.3f}, calls {sum(len(g.x) for g in use)}, ", show("difference", v[:, 0] - v[:, 1], rng))
        value, opening = endings(every), {id(g): g.opening for g in every}
        size = collections.Counter()
        for g in every:
            size[g.stratum] += len(g.x)
        big = size.most_common(1)[0][0]
        for label, use in (("all", every), (f"without {big}", [g for g in every if g.stratum != big])):
            if len({g.date for g in use}) < 5:
                continue
            for name, val in (("Ending", value), ("Opening", opening)):
                part, _between, within = share(use, val)
                v = carry(use, val)
                excess = (v[:, 0] - v[:, 1]).mean()
                ms = np.average([np.exp(g.last).mean() if name == "Ending" else np.exp(g.opening).mean() for g in use], weights=[len(g.x) for g in use])
                gaps = 1 if name == "Ending" else np.average([g.x.shape[1] - 1 for g in use], weights=[len(g.x) for g in use])
                noise = [(e / ms) ** 2 / gaps / within for e in ((trim(last), np.sqrt(np.mean(last ** 2))) if name == "Ending" else (trim(first), np.sqrt(np.mean(first ** 2))))]
                print(f"L3 L4 {sea}, {label}, {name}: dates {100 * part:.0f}% of variance; inside dates SD {100 * within ** .5:.1f}%, marking {100 * noise[0]:.0f} to {100 * noise[1]:.0f}% of that; "
                      + f"near {v[:, 0].mean():+.3f} far {v[:, 1].mean():+.3f} " + show("excess", v[:, 0] - v[:, 1], rng))
    callers(path, rng)


if __name__ == "__main__":
    found = read(sys.argv[1:4])
    shuffled(found) if "--shuffled" in sys.argv else real(found, sys.argv[3])
