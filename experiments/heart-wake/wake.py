"""When does a resting whale first move at the end of its rest? No beat is read here. Usage: wake.py S06_DIR"""
import pathlib
import sys

import numpy as np
import scipy.io
import scipy.signal as sg

RESTS = {"sw14_114a": [(6263, 1028)], "sw15_078a": [(4039, 1040), (5667, 986), (7292, 903)], "sw15_078b": [(4506, 1168), (6366, 1013), (8561, 603)],
         "sw15_085a": [(5839, 929), (7282, 694), (15190, 579), (16251, 543)], "sw15_090a": [(13494, 1130), (15104, 987), (16542, 964), (18086, 1127), (19728, 809)],
         "sw15_090b": [(12053, 1104), (13652, 884), (15099, 959), (16636, 1126), (18272, 796)],
         "sw15_100a": [(4065, 1176), (5741, 782), (13440, 1459), (15487, 1114), (17188, 1166), (19070, 1102)], "sw15_100b": [(10683, 1472), (12748, 1170), (14429, 1131), (16324, 1084)]}


def wakes(folder):
    """tag, start, listed end, first sign of waking: earliest second after which the whale never again keeps still for 20 s

    Still: depth changes by less than 0.1 m/s over 10 s, the body turns by less than 10 degrees in 10 s, and the push
    from 0.1 to 0.6 Hz (a stroke) stays below 3 times its median in the rest.
    """
    out = []
    for tag, spans in RESTS.items():
        m = scipy.io.loadmat(next(pathlib.Path(folder).glob(f"{tag}prh*.mat")), variable_names=["Aw", "p", "fs"])
        fs = float(m["fs"].squeeze())
        A, p = np.nan_to_num(m["Aw"]), np.nan_to_num(m["p"].ravel())
        slow = np.linalg.norm(sg.sosfiltfilt(sg.butter(2, [.1, .6], "band", fs=fs, output="sos"), A, axis=0), axis=1)
        for a, d in spans:
            s = np.arange(a, a + d + 60)
            i = (s * fs).astype(int)
            z = p[i]
            up = np.array([A[k:k + int(fs)].mean(0) for k in i])
            up /= np.linalg.norm(up, axis=1, keepdims=True)
            v = np.abs(np.r_[z[10:] - z[:-10], np.full(10, 9.)]) / 10
            w = np.degrees(np.arccos(np.clip(np.r_[(up[10:] * up[:-10]).sum(1), np.full(10, -1.)], -1, 1)))
            q = np.array([slow[k:k + int(fs)].max() for k in i])
            still = (v < .1) & (w < 10) & (q < 3 * np.median(q[60:d - 60]))
            run = np.convolve(still, np.ones(20), "valid") == 20
            last = np.flatnonzero(run[: d + 40])[-1] + 20  # end of the last 20 still seconds
            out.append((tag, a, a + d, a + int(last)))
    return out


if __name__ == "__main__":
    r = wakes(sys.argv[1])
    print("first movement against the listed end, s: " + ", ".join(f"{t[5:]} {a}: {w - e:+d}" for t, a, e, w in r))
