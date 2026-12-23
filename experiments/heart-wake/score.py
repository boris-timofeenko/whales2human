"""Does the beat of a sleeping whale rise before it wakes? See plan.md.

Usage: python3 -I experiments/heart-wake/score.py S06_DIR --planted | --real        (NumPy, SciPy)
"""
import importlib.util
import itertools
import pathlib
import sys

import numpy as np
import scipy.io
import scipy.signal as sg

spec = importlib.util.spec_from_file_location("wake", pathlib.Path(__file__).with_name("wake.py"))
w = importlib.util.module_from_spec(spec)
spec.loader.exec_module(w)
WEAK = ("sw15_090b", "sw15_100b")
WHALE = dict(sw15_078a="FORK", sw14_114a="SOPH", sw15_078b="NALGENE", sw15_085a="FORK", sw15_090a="PINCHY", sw15_090b="FORK", sw15_100a="LAIUS", sw15_100b="SOPH")
LAST, GAP, BASE = 75, 5, 225  # the piece from 75 to 5 s before waking against that from 225 to 75 s
rng = np.random.default_rng(1)


def rate(hp, fs, usual=None, squeeze=1.):
    if squeeze != 1:
        n = int(len(hp) / squeeze)
        hp = np.stack([np.interp(np.arange(n) * squeeze, np.arange(len(hp)), hp[:, k]) for k in range(3)], 1)
    e = sg.sosfiltfilt(sg.butter(2, .8, fs=fs, output="sos"), np.log(np.sqrt((hp ** 2).sum(1)) + 1e-5))
    e = (e - e.mean()) / e.std()
    top = int(15 * fs)
    c = np.fft.irfft(np.abs(np.fft.rfft(e, 2 * len(e))) ** 2)[:top + 2] / np.arange(len(e), len(e) - top - 2, -1)
    c /= c[0]
    lo, hi = (2.5, 15) if usual is None else (60 / usual / 1.35, 60 / usual / .65)
    k = np.arange(int(lo * fs), min(int(hi * fs), top) + 1)
    k = k[(c[k] >= c[k - 1]) & (c[k] >= c[k + 1])]
    if not len(k) or c[k].max() < .1:
        return np.nan
    i = k[np.argmax(c[k])] if usual else k[c[k] >= .7 * c[k].max()][0]
    a, b, d = c[i - 1:i + 2]
    return 60 * fs / (i + .5 * (a - d) / (a - 2 * b + d))


def rests(folder):
    """fs, band, tag, start, waking, usual rate, first second from which false wakings are taken (after a turn head up)"""
    out, got = [], {}
    for tag, a, end, wake in w.wakes(folder):
        if tag not in got:
            m = scipy.io.loadmat(next(pathlib.Path(folder).glob(f"{tag}prh*.mat")), variable_names=["Aw", "pitch", "fs"])
            fs = float(m["fs"].squeeze())
            got[tag] = fs, sg.sosfiltfilt(sg.butter(3, [1, 4.6], "band", fs=fs, output="sos"), np.nan_to_num(m["Aw"]), axis=0), np.nan_to_num(m["pitch"].ravel())
        fs, hp, pitch = got[tag]
        up = np.array([np.median(pitch[int(k * fs):int((k + 1) * fs)]) > 0 for k in range(a + 60, wake - 20)])
        turn = np.flatnonzero(np.diff(up.astype(int)) == 1)
        first = a + 60 + (int(turn[-1]) + 30 if len(turn) else 0)
        out.append((fs, hp, tag, a, wake, rate(hp[int((a + 60) * fs):int((wake - 10) * fs)], fs), first))
    return out


def rise(r, t, squeeze=1.):
    fs, hp, usual = r[0], r[1], r[5]
    cut = lambda a, b: hp[int(a * fs):int(b * fs)]
    return np.log(rate(cut(t - LAST, t - GAP), fs, usual, squeeze) / rate(cut(t - BASE, t - LAST), fs, usual))


def false(r, squeeze=1.):
    """The same at false wakings, 15 s apart, all pieces done 75 s before the true one"""
    v = np.array([rise(r, t, squeeze) for t in range(r[6] + BASE, r[4] - LAST + 1, 15)])
    return v[np.isfinite(v)]


def flips(x, up=False):
    s = np.array(list(itertools.product((1, -1), repeat=len(x)))) if len(x) <= 16 else rng.choice([-1, 1], (60000, len(x)))
    z = s @ x
    return np.mean(z >= x.sum() - 1e-12) if up else np.mean(np.abs(z) >= abs(x.sum()) - 1e-12)


if __name__ == "__main__":
    every = rests(sys.argv[1])
    good = [r for r in every if r[2] not in WEAK]
    bank = [false(r) for r in good]
    use = [k for k, b in enumerate(bank) if len(b) >= 4]
    print(f"rests on accepted tags {len(good)}, with room for false wakings {len(use)}; change at false wakings {100 * np.mean([bank[k].mean() for k in use]):+.1f}%, spread {100 * np.mean([bank[k].std() for k in use]):.1f}%")
    if "--planted" in sys.argv:
        for grow in (0, .03, .05, .08):
            src = [false(good[k], 1 + grow) for k in use]
            hit = [flips(np.array([rng.choice(s) - bank[k].mean() for s, k in zip(src, use)]), True) < .05 for _ in range(200)]
            print(f"beat {100 * grow:.0f}% faster in the last 70 s: found {np.mean(hit):.2f}", flush=True)
    if "--real" in sys.argv:
        x = np.array([rise(good[k], good[k][4]) for k in use])
        gap = x - np.array([bank[k].mean() for k in use])
        ok = np.isfinite(gap)
        g = gap[ok]
        boot = [g[rng.integers(len(g), size=len(g))].mean() for _ in range(5000)]
        print(f"before waking {100 * x[ok].mean():+.1f}%, above false wakings {100 * g.mean():+.1f}% ({100 * np.quantile(boot, .025):+.1f} to {100 * np.quantile(boot, .975):+.1f}), up in {(g > 0).sum()} of {len(g)} rests, one-sided p {flips(g, True):.4f}")
        by = {}
        for k, v in zip(np.array(use)[ok], g):
            by.setdefault(WHALE[good[k][2]], []).append(v)
        print("   by whale: " + ", ".join(f"{a} {100 * np.mean(v):+.1f}% ({len(v)})" for a, v in by.items()))
        print("   by rest: " + ", ".join(f"{good[k][2][5:]} {100 * v:+.0f}" for k, v in zip(np.array(use)[ok], g)))
