"""Second calculation, no shared code. Usage: check.py S06_DIR  (NumPy, SciPy to read files)

Second differences folded at trial periods. The waking is found anew: the last second after which the depth or the
direction of gravity leaves its place of the minute before.
"""
import glob
import sys

import numpy as np
import scipy.io

R = {"14_114a": [(6263, 1028)], "15_078a": [(4039, 1040), (5667, 986), (7292, 903)], "15_078b": [(4506, 1168), (6366, 1013), (8561, 603)],
     "15_085a": [(5839, 929), (7282, 694), (15190, 579), (16251, 543)], "15_090a": [(13494, 1130), (15104, 987), (16542, 964), (18086, 1127), (19728, 809)],
     "15_090b": [(12053, 1104), (13652, 884), (15099, 959), (16636, 1126), (18272, 796)],
     "15_100a": [(4065, 1176), (5741, 782), (13440, 1459), (15487, 1114), (17188, 1166), (19070, 1102)], "15_100b": [(10683, 1472), (12748, 1170), (14429, 1131), (16324, 1084)]}
rng = np.random.default_rng(3)


def best(x, fs, f):
    t = np.arange(len(x)) / fs
    n = int(12 * fs)
    x = x - np.convolve(x, np.ones(n) / n, "same")
    x = np.clip(x, *np.quantile(x, [.01, .99]))
    turn = np.exp(-2j * np.pi * np.outer(f / 60, t))
    return f[np.argmax(np.abs(turn @ x) ** 2 + np.abs((turn ** 2) @ x) ** 2)]


rows = []
for tag, rests in R.items():
    m = scipy.io.loadmat(glob.glob(f"{sys.argv[1]}/sw{tag}prh*.mat")[0], variable_names=["Aw", "p", "fs"])
    fs, A, p = float(m["fs"][0][0]), np.nan_to_num(m["Aw"]), np.nan_to_num(m["p"].ravel())
    jerk = np.log(np.abs(np.diff(A, 2, axis=0)).sum(1) + 1e-4)
    cut = lambda a, b: jerk[int(a * fs):int(b * fs)]
    for a, d in rests:
        wake = a + d
        for s in range(a + d - 120, a + d + 20):
            i, j = int(s * fs), int((s - 60) * fs)
            g, h = A[i:i + int(5 * fs)].mean(0), A[j:i].mean(0)
            if abs(p[i] - np.median(p[j:i])) > 1 or np.degrees(np.arccos(np.clip(g @ h / np.linalg.norm(g) / np.linalg.norm(h), -1, 1))) > 12:
                wake = s
                break
        u = np.median([best(cut(s, s + 150), fs, np.arange(7, 20, .05)) for s in range(a + d // 2, wake - 160, 40)] or [np.nan])
        if not np.isfinite(u):
            continue
        near = np.arange(.75 * u, 1.3 * u, .03)
        rise = lambda t: np.log(best(cut(t - 80, t - 10), fs, near) / best(cut(t - 220, t - 80), fs, near))
        fake = [rise(t) for t in range(max(a + 280, a + int(.55 * d) + 220), wake - 79, 20)]
        if fake:
            rows.append((tag, wake - a - d, rise(wake), np.mean(fake)))
for word, pick in (("tags with a clear beat", lambda t: t not in ("15_090b", "15_100b")), ("all tags", lambda t: True)):
    g = np.array([r[2] - r[3] for r in rows if pick(r[0])])
    z = rng.choice([-1, 1], (40000, len(g))) @ g
    print(f"{word}: {len(g)} rests, above false wakings mean {100 * g.mean():+.1f}%, median {100 * np.median(g):+.1f}%, up in {(g > 0).sum()}, one-sided p {np.mean(z >= g.sum()):.4f}")
