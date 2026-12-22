"""T-1381. Match the first jump and test residuals on later increments."""
from hashlib import file_digest
from pathlib import Path
from sys import argv

import numpy as np
from scipy.io import loadmat


def groups(folder, ledger):
    days = {}
    for line in ledger.read_text().splitlines():
        digest, path = line.split()
        if not (path.startswith("S06/") and path.endswith("prh10.mat")):
            continue
        key = Path(path).name[:8]
        if key == "sw15_091":
            continue
        source = folder / Path(path).name
        with source.open("rb") as stream:
            if file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError(path)
        m = loadmat(source, squeeze_me=True, variable_names=["p", "pitch", "fs"])
        assert m["fs"] == 10 and m["pitch"].shape == m["p"].shape
        n = len(m["p"]) // 600
        a = np.stack([m[k][:600*n] for k in ("p", "pitch")], axis=1)
        x = a.reshape(n, 600, 2).astype(float)
        ok = np.isfinite(x).all(axis=(1, 2))
        print("input", Path(path).name, n, n-ok.sum(), len(m["p"]) % 600)
        days.setdefault(key, []).append(x[ok, ::10])
    assert sum(map(len, days.values())) == 19 and len(days) == 12
    for day in sorted(days):
        p, a = np.concatenate(days[day]).transpose(2, 0, 1)
        yield day, p, np.sin(a)


def vote(score):
    return (score > 1e-9) + .5 * (abs(score) <= 1e-9)


def mean_abs(x):
    return abs(x).mean(axis=1)


def measure(p, angle, w):
    u = angle[:, :29]
    v = np.diff(p, axis=1)
    num = (u*v[:, :29]).sum(axis=1)
    slope = np.clip(num/np.maximum(1e-8, (u*u).sum(axis=1)), -4, 4)
    pred = angle*slope[:, None]
    j = np.arange(30, 45-w)
    cut = v[:, j+w]
    step = v[:, j]
    # A constant calibration offset cancels in differences after the seam.
    def lag(d, k):
        return mean_abs(d-pred[:, j+k])-mean_abs(d-pred[:, j+k+w])
    a, b = lag(cut, 0), lag(step, 0)
    both = lag(cut, w)
    prior = v[:, :29].mean(axis=1, keepdims=True)
    control = mean_abs(cut-prior)-mean_abs(step-prior)
    left, right = p[:, 30]-p[:, 15], p[:, 45]-p[:, 30]
    turn = (left*right < 0) & (abs(left) >= 1) & (abs(right) >= 1)
    keep = abs(p[:, 30+w]-p[:, 30]) >= .5
    return np.array([len(p), keep.sum(), vote(a[keep]).sum(),
                     vote(-b[keep]).sum(), vote((a-b)[keep]).sum(),
                     vote(control[keep]).sum(), vote(both[keep]).sum(),
                     turn.sum(), (b[turn] > 1e-9).sum()], float)


def stress(p, angle):
    # Added after primary scoring. Reuse the 4 s duration and 11 increments.
    v = np.diff(p, axis=1)
    prior = v[:, :29].mean(axis=1, keepdims=True)
    ref = mean_abs(v[:, :29]-prior)
    keep = abs(p[:, 34]-p[:, 30]) >= .5
    ac = vote(mean_abs(v[:, 34:45]-prior)-ref)
    bc = vote(ref-mean_abs(v[:, 30:41]-prior))
    return ((ac+bc)[keep]/2).mean()


if __name__ == "__main__":
    tables = {w: [] for w in (4, 1, 12)}
    for day, p, angle in groups(Path(argv[1]), Path(argv[2])):
        print("depth", day, stress(p, angle))
        for w, rows in tables.items():
            stats = measure(p, angle, w)
            rows.append(stats)
            print("day", day, w, *stats)
    for w, rows in tables.items():
        m = np.array(rows)
        active = m[:, 1] >= 20
        print("total", w, int(active.sum()), *m.sum(axis=0))
        a, b, rank, null, joint = (m[active, 2:7]/m[active, 1:2]).T
        score = (a+b)/2
        omit = (score.sum()-score)/(len(score)-1)
        print("means", w, a.mean(), b.mean(), score.mean(),
              omit.min(), omit.max(), rank.mean(), null.mean(), joint.mean())
