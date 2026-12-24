"""Does a blue whale choose the course of a lunge by the sun? See plan.md.

Usage: python3 -I experiments/sun-lunge/score.py DIR --compass | --planted | --real      (NumPy, SciPy, pandas, rdata)
DIR holds lungeDataset_Astro.RData and, for each tag, "<tag> 1Hzprh.mat" and "<tag>-GPS.csv".
"""
import pathlib
import sys

import numpy as np
import pandas as pd
import rdata
import scipy.io

D = pathlib.Path(sys.argv[1])
ZONE = 7 * 3600  # the clock of the tags is UTC-7
rng = np.random.default_rng(1)
turn = lambda x: np.angle(np.exp(1j * x))


def sun(t, lat, lon):
    """Bearing from true north and height of the sun, radians. t in unix seconds."""
    d = t / 86400 + 2440587.5 - 2451545
    g, q = np.radians((357.529 + .98560028 * d) % 360), (280.459 + .98564736 * d) % 360
    lon_e = np.radians(q + 1.915 * np.sin(g) + .02 * np.sin(2 * g))
    e = np.radians(23.439 - 3.6e-7 * d)
    ra, de = np.arctan2(np.cos(e) * np.sin(lon_e), np.cos(lon_e)), np.arcsin(np.sin(e) * np.sin(lon_e))
    ha, la = np.radians((18.697374558 + 24.06570982441908 * d) % 24 * 15 + lon) - ra, np.radians(lat)
    return np.arctan2(-np.sin(ha), np.tan(de) * np.cos(la) - np.sin(la) * np.cos(ha)), np.arcsin(np.sin(la) * np.sin(de) + np.cos(la) * np.cos(de) * np.cos(ha))


def tag(name):
    m = scipy.io.loadmat(D / f"{name} 1Hzprh.mat", variable_names=["DN", "p", "pitch", "head"])
    t = (m["DN"].ravel() - 719529) * 86400 + ZONE
    g = pd.read_csv(D / f"{name}-GPS.csv")
    gt = (pd.to_datetime(g.DateTimeUTC) - pd.Timestamp("1970-01-01")).dt.total_seconds().to_numpy()
    lat, lon = g.Lat.to_numpy(), g.Long.to_numpy()
    w = np.where(np.abs(m["pitch"].ravel()) < np.radians(60), np.exp(1j * m["head"].ravel()), 0)
    w = np.nan_to_num(w)
    off = []
    for i in range(len(g) - 1):
        dt = gt[i + 1] - gt[i]
        n, e = (lat[i + 1] - lat[i]) * 111195, (lon[i + 1] - lon[i]) * 111195 * np.cos(np.radians(lat[i]))
        if 300 < dt < 3600 and np.hypot(n, e) > .8 * dt:
            z = w[(t >= gt[i]) & (t < gt[i + 1])]
            if len(z) and abs(z.mean()) > .7:
                off.append(np.exp(1j * (np.arctan2(e, n) - np.angle(z.mean()))))
    return t, w, np.mean(off) if len(off) >= 5 else np.nan, len(off)


def bursts(a, deep=False, night=False):
    ok = (a.lungeDepth > 100) if deep else (a.lungeDepth < 50)
    ok &= (a.solarpos < -6) if night else a.solarpos.between(5, 70)
    u = a[ok].sort_values(["depid", "lunge_dttz"]).copy()
    gap = u.groupby("depid").lunge_dttz.diff()
    u["burst"] = ((gap > 300) | gap.isna()).cumsum()
    u["az"], _ = sun(u.lunge_dttz.to_numpy(), u.ydayMeanLat.to_numpy(), u.ydayMeanLong.to_numpy())
    n = u.groupby("depid").burst.nunique()
    return u[u.depid.isin(n[n >= 10].index)]


def rows(u, tags):
    """For each whale: the mean direction of the course (complex) and the bearing of the sun of each burst."""
    out = {}
    for name, x in u.groupby("depid"):
        t, w, off, _ = tags[name]
        if not np.isfinite(off):
            continue
        k = np.searchsorted(t, x.lunge_dttz.to_numpy())
        z = np.array([w[max(0, i - 10):i].mean() if i >= 10 else 0 for i in k])
        z = np.where(np.abs(z) > .3, z / np.maximum(np.abs(z), 1e-9), np.nan) * off / abs(off)
        c = pd.DataFrame(dict(b=x.burst.to_numpy(), z=z, s=np.exp(1j * x.az.to_numpy()))).dropna().groupby("b").mean()
        if len(c) >= 10:
            out[str(name)] = c.z.to_numpy(), (c.s / np.abs(c.s)).to_numpy()
    return out


def score(r, n=5000):
    mean = lambda z, s: (z * np.conj(s)).real
    total = sum(len(z) for z, _ in r.values())
    real = sum(mean(z, s).sum() for z, s in r.values()) / total
    null = np.array([sum(mean(z, np.roll(s, rng.integers(1, len(s)))).sum() for z, s in r.values()) / total for _ in range(n)])
    each = {k: mean(z, s).mean() - np.mean([mean(z, np.roll(s, i)).mean() for i in range(1, len(s))]) for k, (z, s) in r.items()}
    d = null - null.mean()
    return real - null.mean(), (1 + np.sum(np.abs(d) >= abs(real - null.mean()))) / (n + 1), each


if __name__ == "__main__":
    a = rdata.read_rda(D / "lungeDataset_Astro.RData")["lungeDataset_Astro"]
    u = bursts(a)
    if "--planted" in sys.argv:  # made-up courses that wander from burst to burst; a share of bursts goes at the sun, give or take 50 degrees
        sizes = {k: np.exp(1j * x.groupby("burst").az.first().to_numpy()) for k, x in u.groupby("depid")}
        for share in (0, .1, .2, .3, .4):
            hit = 0
            for _ in range(200):
                r = {}
                for k, s in sizes.items():
                    c = np.exp(1j * (rng.uniform(0, 7) + np.cumsum(rng.normal(0, 1, len(s)))))
                    m = rng.random(len(s)) < share
                    r[k] = np.where(m, s * np.exp(1j * rng.normal(0, .87, len(s))), c), s
                x, p, e = score(r, 300)
                hit += p < .05 and sum(np.sign(v) == np.sign(x) for v in e.values()) >= 5
            print(f"{100 * share:.0f}% of the bursts go by the sun: vote passes in {hit / 2:.0f}% of 200 sets")
        raise SystemExit
    names = sorted(set(u.depid)) if "--deep" not in sys.argv else sorted(set(bursts(a, True).depid))
    tags = {k: tag(k) for k in names if (D / f"{k} 1Hzprh.mat").exists()}
    if "--compass" in sys.argv:
        for k, (_, _, off, n) in tags.items():
            print(f"{k}: way made good minus compass {np.degrees(np.angle(off)):+.0f} degrees, agreement {abs(off):.2f}, {n} stretches")
    if "--real" in sys.argv:
        r = rows(u, tags)
        x, p, e = score(r)
        same = sum(np.sign(v) == np.sign(x) for v in e.values())
        print(f"VOTE: {sum(len(z) for z, _ in r.values())} bursts, {len(r)} whales: towards the sun {x:+.3f}, two-sided p {p:.4f}, same sign in {same} of {len(r)} whales")
        print("  by whale: " + ", ".join(f"{k} {v:+.2f} ({len(r[k][0])})" for k, v in e.items()))
        for word, kw in (("below 100 m by day", dict(deep=True)), ("above 50 m by night", dict(night=True))):
            q = rows(bursts(a[a.depid.isin(names)], **kw), tags)
            if q:
                x, p, e = score(q)
                print(f"{word}: {sum(len(z) for z, _ in q.values())} bursts, {len(q)} whales: {x:+.3f}, p {p:.4f}; " + ", ".join(f"{k} {v:+.2f}" for k, v in e.items()))
