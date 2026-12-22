"""T-1381 scalar replay with explicit depth edits and shifted pitch."""
import hashlib
import math
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

from scipy.io import loadmat


def classify(z):
    return .5 if abs(z) <= 1e-9 else float(z > 0)


def one(z, rad, size, acc):
    x = list(map(math.sin, rad))
    delta = [z[i+1]-z[i] for i in range(29)]
    s = sum(d*t for d, t in zip(delta, x)) / max(1e-8, sum(t*t for t in x[:29]))
    s = max(-4, min(s, 4))
    base = mean(delta)
    off = z[30+size]-z[30]
    trim = z[:30]+z[30+size:]
    shift = z[:30]+[v+off for v in z[30:]]
    assert abs(trim[30]-shift[30]) < 1e-9

    def residual(y, a):
        err = []
        speed = []
        for i in range(30, 45-size):
            vel = y[i+1]-y[i]
            err.append(abs(vel-s*a[i])-abs(vel-s*a[i+size]))
            speed.append(abs(vel-base))
        return mean(err), mean(speed)

    plain, static = residual(z, x)
    acc[0] += 1
    if ((z[15]-z[30])*(z[45]-z[30]) > 0 and
            min(abs(z[15]-z[30]), abs(z[45]-z[30])) >= 1):
        acc[7] += 1
        acc[8] += plain > 1e-9
    if abs(off) < .5:
        return
    if size == 4:
        ref = mean(abs(t-base) for t in delta)
        change = residual(trim, x)[1]
        acc[9] += (classify(change-ref)+classify(ref-static))/2
    first, change = residual(trim, x)
    second, _ = residual(shift, x)
    joint, _ = residual(trim, x[:30]+x[30+size:])
    for i, value in enumerate([first, -second, first-second, change-static, joint]):
        acc[i+2] += classify(value)
    acc[1] += 1


def run():
    result = defaultdict(lambda: [0.]*10)
    tags = 0
    for row in Path(sys.argv[2]).read_text().splitlines():
        pin, name = row.split()
        if not name.startswith("S06/sw") or "091" in name or "prh10" not in name:
            continue
        path = Path(sys.argv[1])/Path(name).name
        if hashlib.sha256(path.read_bytes()).hexdigest() != pin:
            raise ValueError(name)
        tags += 1
        m = loadmat(path, squeeze_me=True, variable_names=["p", "pitch", "fs"])
        assert m["fs"] == 10
        for start in range(0, len(m["p"])-599, 600):
            d, r = [m[k][start:start+600].astype(float) for k in ["p", "pitch"]]
            if not all(map(math.isfinite, d)) or not all(map(math.isfinite, r)):
                continue
            for w in (1, 4, 12):
                one(d[::10].tolist(), r[::10].tolist(), w, result[path.name[:8], w])
    assert tags == 19 and len(result) == 36
    for (day, w), row in sorted(result.items()):
        if w == 4:
            print("depth", day, row[9]/row[1])
        print("day", day, w, *row[:9])


if __name__ == "__main__":
    run()
