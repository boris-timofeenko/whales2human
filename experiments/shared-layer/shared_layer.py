"""Do whales that are apart drift in hunting depth together, as whales that are side by side do?

python -I shared_layer.py clall.txt --plan   power on made-up depths, never the true ones
python -I shared_layer.py clall.txt          the score and the checks
Definitions are in plan.md. Needs NumPy.
"""
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "companion-depth"))
import companion_depth as cd  # noqa: E402

CLOCK = {t: o for g in cd.CLOCK.values() for t, o in g.items()}
CLOCK.update({"sw19_241a": 0, "sw19_241b": 4230.0,
              "sw14_106a": 0, "sw14_106b": 12898.0, "sw14_114a": 0, "sw14_114b": 4286.0, "sw15_100a": 0, "sw15_100b": 2751.0,
              "sw17_182a": 0, "sw17_182b": 1283.0, "sw17_186a": 0, "sw17_186b": 21907.0,
              "sw19_254a": 0, "sw19_255b": 16.12 * 3600, "sw19_255c": 16.98 * 3600})


def trio(day, letters):
    return [(day + a, day + b) for a, b in combinations(letters, 2)]


TOGETHER = {"2002-09-11": trio("sw02_254", "abc"), "2010-08-10": trio("pm10_222", "ab"), "2010-08-16": trio("pm10_228", "ab"),
            "2014-04-29": trio("sw14_119", "ab"), "2015-03-02": trio("sw15_061", "bc"), "2015-03-19": trio("sw15_078", "acd"),
            "2015-03-31": trio("sw15_090", "ab"), "2015-04-01": trio("sw15_091", "ab"), "2018-05-20": trio("sw18_140", "ab"),
            "2021-08-03": trio("sw21_215", "ab"), "2019-08-29": trio("sw19_241", "ab")}
FAR = {"2017-07-01": trio("sw17_182", "ab"), "2017-07-05": trio("sw17_186", "ab"),
       "2019-09-12": [("sw19_254a", "sw19_255b"), ("sw19_254a", "sw19_255c"), ("sw19_255b", "sw19_255c")]}
QUIET = {"2015-03-19": [("sw15_078a", "sw15_078b"), ("sw15_078b", "sw15_078c")], "2014-04-16": trio("sw14_106", "ab"),
         "2014-04-24": trio("sw14_114", "ab"), "2015-04-10": trio("sw15_100", "ab")}
APART = {**FAR, **QUIET}
SONAR = {"sw17_182": 28687, "sw17_186": 55689}  # first active sonar on the clock of whale a
DRAWS, SEED = 9999, 20261222


def tags(*sets):
    return sorted({t for s in sets for pairs in s.values() for p in pairs for t in p})


def load(path):
    clicks = cd.read(path, set(CLOCK))
    H = {}
    for t, o in CLOCK.items():
        rows = np.array([h[:3] for h in cd.hunts(clicks[t], o)]).reshape(-1, 3)
        H[t] = rows[rows[:, 0] >= cd.AIRGUNS_END] if t.startswith("sw02_254") else rows
    return H


def links(H, sets, least=300, before=None):
    """{(date, a, b): matrix of hunts that overlap by `least` seconds} for pairs with three matched hunts on both sides."""
    out = {}
    for date, pairs in sets.items():
        for a, b in pairs:
            A, B = H[a], H[b]
            w = np.minimum(A[:, None, 1], B[None, :, 1]) - np.maximum(A[:, None, 0], B[None, :, 0]) >= least
            if before and a[:8] in before:
                w &= (A[:, None, 1] < before[a[:8]]) & (B[None, :, 1] < before[a[:8]])
            if min(w.any(0).sum(), w.any(1).sum()) >= 3:
                out[date, a, b] = w.astype(float)
    return out


def parts(L, Z):
    """Numerator and denominator per pair. Z holds one row of depths per draw for each whale."""
    num, den = [], []
    for (_, a, b), w in L.items():
        x, y = (Z[t] - Z[t].mean(1, keepdims=True) for t in (a, b))
        num.append(((x @ w) * y).sum(1))
        den.append(np.sqrt((x ** 2 @ w.sum(1)) * (y ** 2 @ w.sum(0))))
    return np.array(num), np.array(den)


def agree(L, Z):
    n, d = parts(L, Z)
    return n.sum(0) / d.sum(0)


def turned(Z, rng, n):
    """Each whale's depths turned round by its own random amount, n times."""
    out = {}
    for t, z in Z.items():
        k = len(z)
        out[t] = z[(np.arange(k)[None] + rng.integers(k, size=(n, 1))) % k]
    return out


def test(L, Z, rng, n=DRAWS):
    got = agree(L, {t: z[None] for t, z in Z.items()})[0]
    null = agree(L, turned(Z, rng, n))
    return got, null.mean(), (1 + (null >= got - 1e-12).sum()) / (n + 1)


def interval(L, Z, rng, n=4999):
    """Values of the score with dates drawn with replacement."""
    num, den = (v[:, 0] for v in parts(L, {t: z[None] for t, z in Z.items()}))
    dates = sorted({k[0] for k in L})
    of = np.array([[k[0] == d for k in L] for d in dates], float)
    pick = rng.multinomial(len(dates), np.ones(len(dates)) / len(dates), size=n)
    return (pick @ (of @ num)) / (pick @ (of @ den))


def made_up(H, share, tau, rng):
    grid = np.arange(-1e4, 2e5, 600.0)
    k = np.exp(-600 / tau)

    def drift():
        e, x = rng.standard_normal(len(grid)), np.empty(len(grid))
        x[0] = e[0]
        for i in range(1, len(grid)):
            x[i] = k * x[i - 1] + np.sqrt(1 - k * k) * e[i]
        return x
    common, Z = {}, {}
    for t, h in H.items():
        day = "sw19_254" if t.startswith("sw19_255") else t[:8]
        g = common.setdefault(day, drift())
        m = h[:, :2].mean(1)
        Z[t] = np.sqrt(share) * np.interp(m, grid, g) + np.sqrt(1 - share) * np.interp(m, grid, drift())
    return Z


def power(H, rng, runs=200):
    T, A = links(H, TOGETHER), links(H, APART)
    print("share memory_h | together passes | apart passes")
    for tau in (3600, 10800):
        for share in (0, .3, .5, .7):
            p = np.array([[test(L, Z, rng, 199)[2] for L in (T, A)] for Z in (made_up(H, share, tau, rng) for _ in range(runs))])
            print("%.1f %d | %3.0f%% | %3.0f%%" % (share, tau // 3600, *(100 * (p <= .05).mean(0))), flush=True)
    # together share .5, apart none: how often does the rule say "together"?
    hit = 0
    for _ in range(runs):
        near, far = made_up(H, .5, 7200, rng), made_up(H, 0, 7200, rng)
        ok = test(T, near, rng, 199)[2] <= .05 < test(A, far, rng, 199)[2]
        hit += ok and np.quantile(interval(T, near, rng, 999) - interval(A, far, rng, 999), .025) > 0
    print("together .5 and apart 0: the rule says TOGETHER in %.0f%%" % (100 * hit / runs))


def line(name, L, Z, rng, n=DRAWS):
    if not L:
        print("%-46s no pair has three matched hunts" % name)
        return
    got, null, p = test(L, Z, rng, n)
    print("%-46s %2d pairs %2d dates %3d links  %+.2f (chance %+.2f) p %.4f" % (
        name, len(L), len({k[0] for k in L}), sum(w.sum() for w in L.values()), got, null, p))
    return got, p


def score(H, rng):
    Z = {t: h[:, 2] for t, h in H.items()}
    T, A = links(H, TOGETHER), links(H, APART)
    print("THE SCORE")
    (_, pt), (_, pa) = line("Together", T, Z, rng), line("Apart", A, Z, rng)
    bt, ba = interval(T, Z, rng), interval(A, Z, rng)
    lo, hi = np.quantile(bt - ba, [.025, .975])
    print("95%% by date: together %+.2f to %+.2f, apart %+.2f to %+.2f, difference %+.2f to %+.2f" % (
        *np.quantile(bt, [.025, .975]), *np.quantile(ba, [.025, .975]), lo, hi))
    print("By the plan:", "A WIDE LAYER" if pa <= .05 else "BEING TOGETHER" if pt <= .05 and lo > 0 else "UNDECIDED")
    print("\nCHECKS")
    line("Apart, 5 to 65 km", links(H, FAR), Z, rng)
    line("Apart, few shared sounds", links(H, QUIET), Z, rng)
    line("Apart, 2017 only before active sonar", links(H, APART, before=SONAR), Z, rng)
    for least in (60, 600):
        for name, s in (("Together", TOGETHER), ("Apart", APART)):
            line("%s, overlap %d min" % (name, least // 60), links(H, s, least), Z, rng)
    for name, L in (("Together", T), ("Apart", A)):
        for d in sorted({k[0] for k in L}):
            line("%s without %s" % (name, d), {k: w for k, w in L.items() if k[0] != d}, Z, rng, 1999)


if __name__ == "__main__":
    H = load(sys.argv[1])
    generator = np.random.default_rng(SEED)
    power(H, generator) if "--plan" in sys.argv else score(H, generator)
