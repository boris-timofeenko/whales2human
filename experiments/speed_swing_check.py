"""Second implementation of the speed forecast. Compare local cases only."""
import argparse
import hashlib
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import rdata
from scipy import linalg, optimize, special


PAST = {"05-199": ("199a", "199b", "199c"), "17-182": ("182a", "182b"),
        "17-186": ("186a", "186b")}
TEST = {"19-1": ("241a", "241b"), "19-3": ("244a", "245a"),
        "19-8": ("255b", "255c"), "19-9": ("259a", "259b")}
END = {"17-182": "2017-07-01T22:18Z", "17-186": "2017-07-06T04:12Z"}


def read(path, sha, fields):
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(f"Unexpected input {path.name}")
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        obj = rdata.conversion.convert(rdata.parser.parse_file(path))
    frame = obj["mtab"][fields + ["depth_first"]].copy()
    frame.columns = ["tag", "utc", "stroke", "count", "z"]
    frame["base"] = np.asarray(obj["fitBool_baseline"]).ravel() if fields[0] == "ind" else 1
    return frame


def channel(raw, group, tag):
    f = raw.loc[raw.tag == f"sw{group[:2]}_{tag}"].drop(columns="tag").astype(float)
    f = f.sort_values("utc")
    f["row"] = f.index.astype("int64")
    ticks = f.utc.to_numpy() * 10
    f.index = ticks.round().astype("int64")  # tenths of a second
    assert len(f) > 5 and np.all(abs(ticks - f.index) < 1e-4) and np.all(np.diff(f.index) == 600)
    if group in END:
        f.loc[f.utc > pd.Timestamp(END[group]).timestamp(), "base"] = 0
    assert f["count"].min() >= 0
    f["buzz"] = f["count"].clip(upper=1)
    f["ok"] = f.base.eq(1).rolling(6).sum().eq(6) & f.z.rolling(6).mean().notna()
    for key in ("stroke", "buzz"):
        f["ok"] &= f[key].shift().rolling(5).mean().notna()
    f["change"] = f.z.diff().abs().diff().abs()
    return f


def histories(f, donor):
    d, s, x = f.z.diff(), f.stroke.shift(), f.buzz.shift()
    marks = [x.shift().rolling(4).mean()] if donor else [x, x.rolling(5).mean()]
    return pd.concat([f.z, d, d.abs(), np.sign(d), d.shift(), f.z.diff(5), s,
                      s.rolling(5).mean(), *marks, f.change, f.change.rolling(4).mean()], axis=1)


def sample(raw, groups):
    tables = []
    for group, names in groups.items():
        for a, b in zip(names, names[1:] + names[:1]):
            A, B = channel(raw, group, a), channel(raw, group, b)
            # Complete grids imply constant relative phase. Join by exact timestamps.
            t = B.index
            lag = 300 + (t[0] - A.index[0] - 300) % 600
            u = t - lag
            v = u + ((lag + 1200 + 599) // 600) * 600
            pre = t - (2 + lag // 600) * 600  # strictly before u - 60 s
            take = B.ok & B.z.ge(20) & A.ok.reindex(u).eq(True).to_numpy()
            follow = B.base.shift(-1).eq(1) & B.base.shift(-2).eq(1)
            future = A.buzz.where(A.base.eq(1) & A.base.shift(-1).eq(1)).reindex(v)
            info = pd.DataFrame(dict(group=group, A=a, B=b, row=B.row, hour=t // 36000,
                                     cue_row=A.row.reindex(u-600).to_numpy(), lag=lag/10,
                                     x=A.buzz.reindex(u-600).to_numpy(), y=B.change.shift(-2),
                                     pre=B.change.reindex(pre).to_numpy(), future=future.to_numpy(),
                                     decoy_row=A.row.reindex(v).where(future.notna()).to_numpy()))
            both = histories(A, True).reindex(u).set_axis(t)
            gap = A.z.reindex(u).to_numpy() - B.z
            both["gap"], both["toward"] = gap.abs(), (gap * B.z.diff() > 0).astype(int)
            full = pd.concat([info, histories(B, False), both], axis=1, ignore_index=True)
            full.columns = list(info) + [f"k{i}" for i in range(25)]
            full["start_only"] = A.buzz.where(A.base.eq(1)).reindex(v).to_numpy()
            tables.append(full.loc[take & follow & info.y.notna()])
    return pd.concat(tables, ignore_index=True)


def forecast(train, test):
    features = [f"k{i}" for i in range(25)] + ["lag"]
    mu = train[features].mean()
    sd = train[features].std(ddof=0).replace(0, 1)

    def design(data):
        return np.column_stack([np.ones(len(data)), (data[features] - mu) / sd])

    X, Z = design(train), design(test)
    for key, n in (("H", 13), ("C", 27)):
        # Augmented least squares by SVD, excluding intercept from penalty.
        matrix = np.vstack([X[:, :n], np.sqrt(10) * np.eye(n)[1:]])
        fit = linalg.lstsq(matrix, np.r_[train.y.to_numpy(), np.zeros(n-1)])[0]
        test[key] = np.maximum(2, Z[:, :n] @ fit)

    def gradient(w):
        return X.T @ (special.expit(X @ w) - train.x.to_numpy()) + 10 * np.r_[0., w[1:]]

    fit = optimize.root(gradient, np.zeros(X.shape[1]), method="lm")
    assert fit.success and max(abs(gradient(fit.x))) < 1e-7
    test["q"] = special.expit(Z @ fit.x)
    test["r"] = test.x - test.q
    test["F"] = test.C + 2 * test.r
    test["decoy"] = test.C + 2 * (test.future - test.q)
    for key in ("H", "C", "F", "decoy"):
        test["loss_" + key] = (test[key] - test.y)**2
    test["gain"] = test.loss_C - test.loss_F


def check(actual, csv):
    expected = pd.read_csv(csv).set_index("row", verify_integrity=True).sort_index()
    actual = actual.set_index("row", verify_integrity=True).sort_index()
    pd.testing.assert_index_equal(expected.index, actual.index)
    for key in ("group", "A", "B", "hour", "cue_row", "x", "decoy_row", "future"):
        pd.testing.assert_series_equal(expected[key], actual[key], check_dtype=False, check_exact=True)
    # Decimal export and floating-point seconds differ slightly from integer clock ticks.
    for key in ("lag", "y", "pre", "H", "C", "q", "r", "F", "decoy", "gain",
                "loss_H", "loss_C", "loss_F", "loss_decoy"):
        tol = 2e-7 if key.startswith("loss") or key in ("lag", "gain") else 2e-9
        np.testing.assert_allclose(expected[key], actual[key], atol=tol, rtol=0, err_msg=key)
    actual["s"] = (actual.y - actual.C) * actual.r
    actual["v"] = actual.r**2
    by_b = actual.groupby(["group", "B"])[["loss_H", "loss_C", "loss_F", "s", "v"]].mean()
    # Post hoc. Separate nonnegative slope for each B, fitted with test outcomes.
    by_b["ceiling"] = by_b.s.clip(lower=0)**2 / by_b.v
    pairs = by_b.drop(columns=["s", "v"]).groupby(level=0).mean()
    print("Verified", len(actual), "cases with", int(actual.x.sum()), "marks")
    print(pairs.to_string(float_format="%.9f"))
    print("Equal pairs", pairs.mean().to_dict())
    print("Mean cross term and mean square", by_b[["s", "v"]].mean().to_dict())
    # Alternate decoy coverage in the recount. Keep only the start mask.
    relaxed = actual.dropna(subset=["start_only"]).copy()
    alt = relaxed.C + 2 * (relaxed.start_only - relaxed.q)
    relaxed["alt_loss"] = (relaxed.y - alt)**2
    print("Start mask only", len(relaxed), relaxed.groupby(["group", "B"])[
        ["alt_loss", "loss_F"]].mean().groupby(level=0).mean().mean().to_dict())

    # Post hoc. A forecast that is too low can benefit from any upward move.
    # Let each wearer have its best constant correction, then one per flag.
    errors = actual.y - actual.C
    print(actual.assign(error=errors).groupby(["B", "x"])[["error", "gain"]].mean())
    for keys in (["B"], ["B", "x"]):
        bias = errors.groupby([actual[k] for k in keys]).transform("mean")
        loss = (errors - bias)**2
        print("Hindsight offsets", keys, loss.groupby([actual.group, actual.B]).mean()
              .groupby(level=0).mean().mean())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("cases", type=Path)
    args = parser.parse_args()
    past = read(args.inputs / "Manuscript_mtab_etab.Rd",
                "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
                ["Tag_ID", "Start_UTC", "fl_rate", "nBUZZ"])
    test = read(args.inputs / "Supplementary_data.Rdata",
                "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
                ["ind", "datetime", "fluken", "BUZZ_pres"])
    sample_test = sample(test, TEST)
    forecast(sample(past, PAST), sample_test)
    check(sample_test, args.cases)
