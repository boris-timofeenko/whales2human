"""T01 / #1396. Predict variation in net vertical speed over two future minutes."""

import argparse
import sys
from collections import Counter
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from repeated_buzz import TEST, TRAIN, fit, load, logistic, weights

STEP = 2.0


def swings(z):
    return np.abs(np.diff(np.abs(np.diff(z))))


def history(tag, i, donor=False):
    past = swings(tag.depth[i-5:i+1])
    return tag.history(i, donor) + [past[-1], past.mean()]


def issue(a, b, j, i, lag):
    """No access to later bins. j and i index boundary depths, not completed bins."""
    h = history(b, i)
    gap = a.depth[j] - b.depth[i]
    shared = h + history(a, j, donor=True) + [
        abs(gap), lag, float(gap * (b.depth[i] - b.depth[i-1]) > 0)]
    return h, shared, int(a.buzz[j-1])


def controls(a, b, j, i, offset):
    # The entire pre-window is covered by the five required B bins.
    k = np.searchsorted(b.time, a.time[j-1] + offset) - 1
    assert i-3 <= k <= i-2 and b.time[k] < a.time[j-1] + offset
    pre = swings(b.depth[k-2:k+1])[0]
    # Negative control only. Require a complete later masked minute.
    u = np.searchsorted(a.time, b.time[i] + 120 - offset)
    if u+1 < len(a.time) and a.use[u:u+2].all() and np.isfinite(a.buzz[u]):
        return pre, a.row[u], a.buzz[u]
    return pre, None, np.nan


def cases(tags, groups, offset=0):
    records = []
    for group, names in groups.items():
        counts = Counter()
        for source, receiver in zip(names, names[1:] + names[:1]):
            a, b = tags[source], tags[receiver]
            for i, t in enumerate(b.time):
                if not b.covered(i):
                    counts["B_history"] += 1
                    continue
                if b.depth[i] < 20:
                    counts["shallow"] += 1
                    continue
                j = np.searchsorted(a.time, t - offset - 30, side="right") - 1
                if not a.covered(j) or t - a.time[j] - offset >= 90:
                    counts["A_history_or_clock"] += 1
                    continue
                lag = t - a.time[j] - offset
                assert 30 <= lag < 90
                h, shared, x = issue(a, b, j, i, lag)
                z = b.depth[i:i+3]
                if len(z) < 3 or not b.use[i:i+3].all() or not np.isfinite(z).all():
                    counts[f"lost{x}"] += 1
                    continue
                counts[f"kept{x}"] += 1
                pre, decoy_row, future = controls(a, b, j, i, offset)
                records.append(dict(group=group, A=source, B=receiver, row=b.row[i],
                                    cue_row=a.row[j-1], lag=lag, hour=int(t // 3600),
                                    H_inputs=h, C_inputs=shared, x=x, y=swings(z)[0],
                                    pre=pre, decoy_row=decoy_row, future=future))
        assert sum(counts.values()) == sum(len(tags[n].time) for n in names)
        print(group, offset, sum(counts.values()), dict(counts))
    return pd.DataFrame(records)


def ridge(x, y):
    center, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale == 0] = 1
    z = (x - center) / scale
    slopes = np.linalg.solve(z.T @ z + 10 * np.eye(z.shape[1]), z.T @ (y - y.mean()))
    return lambda v: np.maximum(STEP, y.mean() + ((v-center)/scale) @ slopes)


def train(df):
    h, c = np.stack(df.H_inputs), np.stack(df.C_inputs)
    y = df.y.to_numpy()
    return ridge(h, y), ridge(c, y), fit(c, df.x.to_numpy())


def predict(df, models):
    own, shared, propensity = models
    c = np.stack(df.pop("C_inputs"))
    df["H"] = own(np.stack(df.pop("H_inputs")))
    df["C"] = shared(c)
    df["q"] = logistic(propensity(c))
    df["r"] = df.x - df.q
    df["F"] = df.C + STEP * df.r
    df["decoy"] = df.C + STEP * (df.future - df.q)
    for name in ["H", "C", "F", "decoy"]:
        df["loss_" + name] = (df.y - df[name])**2
    df["gain"] = df.loss_C - df.loss_F
    return df


def rotations(df):
    rng = np.random.default_rng(2212)
    w = weights(df)
    draws = np.zeros(1999)
    r = df.r.to_numpy()
    error = (df.y - df.C).to_numpy()
    mixed = 0
    for ix in df.groupby(["B", "hour"], sort=True).indices.values():
        n = len(ix)
        if df.x.iloc[ix].nunique() == 2:
            mixed += n
        shifts = (np.arange(n)[None, :] - np.arange(n)[:, None]) % n
        d = STEP * r[ix][shifts]
        gains = (d * (2 * error[ix] - d)) @ w[ix]
        draws += gains[rng.integers(n, size=len(draws))]
    exceed = int((draws >= w @ df.gain - 1e-10).sum())
    print("rotations: mixed rows, mean, >= observed, tail",
          mixed, draws.mean(), exceed, (exceed+1)/2000)
    return (exceed+1)/2000


def report(df, label):
    w = weights(df)
    h, c, f = w @ df[["loss_H", "loss_C", "loss_F"]].to_numpy()
    # For any k >= 0, C minus adjusted loss is 2*k*cross - k*k*square.
    cross = w @ (df.r * (df.y - df.C))
    square = w @ (df.r**2)
    best = max(0., cross) / square if square else 0.
    print(label, len(df), int(df.x.sum()), int((df.gain > 0).sum()),
          "H C F gain", h, c, f, c-f, "best k, gain", best, best*cross)
    return h, c, f


def evaluate(df, shifted):
    print("label, N, buzzes, F closer than C, losses and bound")
    for name, subset in df.groupby("B"):
        report(subset, name)
    gains = {}
    for group, subset in df.groupby("group"):
        _, c, f = report(subset, group)
        gains[group] = c-f
        print("raw mean before and after by x", subset.groupby("x")[["pre", "y"]].mean())
    h, c, f = report(df, "overall")
    print("lag range", df.lag.min(), df.lag.max())
    if (len(df) < 200 or len(gains) != 4 or df.groupby("group").size().min() < 20
            or df.groupby("group").x.nunique().min() != 2):
        print("inconclusive")
        return
    g = np.array(list(gains.values()))
    dropped = {k: (g.sum()-v)/3 for k, v in gains.items()}
    flips = np.array(list(product([-1, 1], repeat=4))) @ g / 4
    print("drop one", dropped, "sign flips >= observed", (flips >= g.mean()-1e-10).sum(), "/16")
    pre, post = (df.groupby(["group", "x"])[["pre", "y"]].mean()
                 .groupby(level=0).diff().dropna().mean())
    print("raw contrasts before, after", pre, post)
    matched = df.dropna(subset=["future"])
    future_gain = weights(matched) @ (matched.loss_decoy - matched.loss_F)
    print("future control", len(matched), "F, decoy",
          weights(matched) @ matched[["loss_F", "loss_decoy"]].to_numpy())
    tail = rotations(df)
    checks = {"1% vs H": f <= .99*h, "1% vs C": f <= .99*c,
              "3 incl 241": (g > 0).sum() >= 3 and gains["19-1"] > 0,
              "deletions": min(dropped.values()) > 0, "rotation": tail <= .05,
              "pre": post > max(pre, 0.), "future": future_gain > 0}
    for label, alt in [("even", df[df.row % 2 == 0]), *shifted.items()]:
        _, ac, af = report(alt, label)
        checks[label] = ac > af
    print("failed guards", [name for name, ok in checks.items() if not ok])
    print("candidate" if all(checks.values()) else "retire")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("cases", type=Path)
    args = parser.parse_args()
    fit_rows = cases(load(args.inputs, False), TRAIN)
    models = train(fit_rows)
    test = load(args.inputs, True)
    df = predict(cases(test, TEST), models)
    shifted = {offset: predict(cases(test, TEST, offset), models) for offset in (-20, 20)}
    evaluate(df, shifted)
    df.to_csv(args.cases, index=False, float_format="%.12g", lineterminator="\n")


if __name__ == "__main__":
    main()
