"""Two neighbour banks, exact date exclusion and frozen combinations."""

from collections import defaultdict
from functools import lru_cache

import numpy as np
from calls import fit_step


def subset(z, j):
    return {k: v[j] for k, v in z.items()}


def join(parts):
    return {k: np.concatenate([b[k] for b in parts]) for k in parts[0]}


def clip(x):
    return np.clip(x, 0.0, 1.0)


def indicator(c, ii, src):
    return (4 * np.maximum(c.A[src], c.B[ii]) >= 5 * np.minimum(c.A[src], c.B[ii])).astype(float)


class Design:
    def __init__(self, catalog):
        self.c = catalog
        self.fit = lru_cache(maxsize=None)(self.fit)
        self.oof = lru_cache(maxsize=None)(self.oof)

    def basis(self, dates, ii):
        # Later answer columns appear in y and retrospective summaries only.
        c = self.c
        near, wide = c.neighbors(dates, ii)
        g = c.b2[near]
        h = c.a2[near]
        ctr = np.sort(g, axis=1)[:, 7]
        med = np.sort(h, axis=1)[:, 7]
        dv = np.abs(h - med[:, None])
        mad = np.sort(dv, axis=1)[:, 7]
        e = (np.abs(g - ctr[:, None]) > 30000).astype(int)
        k = e.sum(1)
        p = k / 15
        r = (1 + c.R[wide].sum(1)) / 27
        q = (1 + (np.abs(c.b2[wide] - ctr[:, None]) > 30000).sum(1)) / 27
        R = c.R[near]
        h1 = R.sum(1)
        below = (e * (1 - R)).sum(1)
        u = (k - below + 5 * p) / (h1 + 5) - (below + 5 * p) / (20 - h1)
        old1 = []
        old2 = []
        for i, t in zip(ii, ctr, strict=True):
            history = c.prior[i]
            old1.append(sum(abs(v - 10 * int(t)) > 300000 for _, v in history))
            old2.append(
                sum(abs(int(c.B[i]) * v - 10 * int(t) * a) > 300000 * a for a, v in history)
            )
        n = c.nhist[ii]
        return dict(
            ii=ii,
            t=ctr,
            k=k,
            p=p,
            r=r,
            q=q,
            u=u,
            v=h1 / 15,
            med=med,
            mad=mad,
            dev=dv - mad[:, None],
            x=np.abs(c.a2[ii] - med) - mad,
            y=(np.abs(c.b2[ii] - ctr) > 30000).astype(int),
            day=c.dates[ii],
            n=n,
            habs=(np.asarray(old1) + 5 * p) / (n + 5),
            hrel=(np.asarray(old2) + 5 * p) / (n + 5),
        )

    def fit(self, dates):
        ix = np.flatnonzero(np.isin(self.c.dates, dates))
        assert set(dates) <= set(self.c.D) and len(set(dates)) > 1
        z = self.basis(dates, ix)
        return fit_step(z["k"], z["y"], z["x"], z["day"])

    def apply(self, dates, ii):
        z = self.basis(dates, ii)
        cut, delta, _ = self.fit(dates)
        z["cut"] = np.full(len(ii), cut, dtype=int)
        z["delta"] = np.full(len(ii), float(delta))
        return z

    def oof(self, dates):
        sub = []
        for day in dates:
            train = tuple(d for d in dates if d != day)
            sub.append(self.apply(train, np.flatnonzero(self.c.dates == day)))
        return join(sub)

    def held(self, dates, day):
        assert day not in dates
        return self.apply(dates, np.flatnonzero(self.c.dates == day))


def fixed(c, z, src=None, shift="all"):
    """Current context stays in place. Donors replace the specified channel(s)."""
    ii = z["ii"]
    if src is None:
        src = ii
    first = src if shift in ("all", "opening") else ii
    second = src if shift in ("all", "a3") else ii
    prior = src if shift in ("all", "history") else ii
    M = indicator(c, ii, first)
    H = np.where((c.H[ii] >= 0) & (c.H[prior] >= 0), c.H[prior], -1)
    p = z["p"]
    r = z["r"]
    q = z["q"]
    u = z["u"]
    v = z["v"]
    x = np.abs(c.a2[second] - z["med"]) - z["mad"]
    delta = z["delta"]
    cut = z["cut"]
    sign = np.sign(delta)
    s = clip(p + delta * (x * sign >= cut))
    ctrl = clip(p[:, None] + delta[:, None] * (z["dev"] * sign[:, None] >= cut[:, None])).mean(1)
    d = 0.9 * s + 0.1 * M
    avail = H >= 0
    hist = np.where(avail, H, s)
    hu = np.where(avail, 0.9 * s + 0.1 * H, s)
    b = clip(s + 0.1 * (M - r) * u)
    full = clip(s + (0.9 * r + 0.1 * M - v) * u)
    out = dict(
        base=p,
        step=s,
        peer_step=ctrl,
        flag=M,
        hflag=hist,
        direct=d,
        direct_ready=np.where(c.Mok[ii], d, s),
        from_p=0.9 * p + 0.1 * M,
        hist=hu,
        veto=np.where(M == 1, p, s),
        veto_h=np.where(H == 1, p, s),
        direct_noA3=0.9 * ctrl + 0.1 * M,
        bridge=b,
        bridge_ready=np.where(c.Mok[ii], b, s),
        bridge_noA3=clip(ctrl + 0.1 * (M - r) * u),
        bridge_full=full,
        bridge_full_noM=clip(s + (r - v) * u),
        q25=q,
        step_q=0.9 * s + 0.1 * q,
    )
    for key, values in [
        ("abs", z["habs"]),
        ("rel", z["hrel"]),
        ("half", (z["habs"] + z["hrel"]) / 2),
    ]:
        for extra, ok in [("", z["n"] >= 1), ("_3", z["n"] >= 3), ("_H", c.H[ii] >= 0)]:
            base = np.where(ok, values, p)
            out[key + extra] = base
            out[key + extra + "_step"] = clip(base + (s - p))
    return out


def rotations(c, frame, one=False):
    """Expansion to donor-target pairs; average nonzero offsets inside each block."""
    groups = defaultdict(list)
    for j, i in enumerate(frame["ii"]):
        groups[c.blocks[i]].append(j)
    targets = []
    source = []
    for g in groups.values():
        n = len(g)
        for j, i in enumerate(g):
            for h in range(1, 2) if one or n == 1 else range(1, n):
                targets.append(i)
                source.append(frame["ii"][g[(j - h) % n]])
    return np.array(targets), np.array(source)


def rotated_loss(c, z, predict, shift="all", one=False):
    idx, src = rotations(c, z, one)
    zz = subset(z, idx)
    pred = predict(zz, src, shift)
    cnt = np.bincount(idx)
    return {m: np.bincount(idx, (vals - zz["y"]) ** 2) / cnt for m, vals in pred.items()}


SMALL = ["base", "step", "flag", "hflag"]
STACK = ["base", "step", "bridge", "bridge_full", "direct", "hist", "q25", "abs_step", "rel_step"]
