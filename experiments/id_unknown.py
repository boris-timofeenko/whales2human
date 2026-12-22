"""Simulate missing catalogue IDs on the frozen T-1399 sample."""
import hashlib
from pathlib import Path
import runpy
import sys

import numpy as np
from sklearn.pipeline import make_pipeline

script = Path(sys.argv[3])
if hashlib.sha256(script.read_bytes()).hexdigest() != (
        "fc08fe9500aa6a4cb396340703cd7e09c65844794589035b309c1663a47b5e5e"):
    raise ValueError("Use the pinned T-1399 script")
p = runpy.run_path(str(script))
g = p["g"]
days, keep, y = p["days"], p["keep"], p["y"]
assert g["support"] == (190, 4, 6)


def trials(x):
    for date in g["score_days"]:
        test = (days == date) & keep
        actual = y[test]
        for hidden in ["intact"] + sorted(set(actual)):
            train = (days != date) & (y != hidden)
            fit = make_pipeline(g["StandardScaler"](), g["LogisticRegression"](
                solver="liblinear", multi_class="ovr", class_weight="balanced",
                C=1, random_state=1, max_iter=500)).fit(x[train], y[train])
            assert set(actual) - set(fit.classes_) == set(actual) & {hidden}
            prob = fit.predict_proba(x[test])
            pred = fit.classes_[prob.argmax(axis=1)]
            for a, b, s in zip(actual, pred, prob.max(axis=1)):
                yield date, hidden, a, b, s


def counts(rows, cut=.90):
    _, h, a, b, s = rows.T
    out = h == a
    offer = s.astype(float) >= cut
    return np.array([sum(out), sum(out & offer), sum(~out),
                     sum(offer & (a == b)), sum(~out & offer & (a != b))])


def rates(c):
    n, false, k, right, wrong = c
    return [false/n, right/(right+wrong) if right+wrong else np.nan, right/k]


def audit(name, x):
    rows = np.array(list(trials(x)), dtype=object)
    intact = rows[:, 1] == "intact"
    print(name, "intact", counts(rows[intact]), "forced", counts(rows[intact], 0))
    if name == "profile":
        assert counts(rows[intact], 0)[3] == 142
    a = rows[~intact]
    assert counts(a)[0] == 190
    print(name, "pooled", counts(a), rates(counts(a)), "forced", counts(a, 0))
    daily, auc = [], []
    for d in g["score_days"]:
        day = a[a[:, 0] == d]
        daily.append(rates(counts(day)))
        scores = []
        for label in sorted(set(day[:, 1])):
            f = day[day[:, 1] == label]
            z = f[:, 4].astype(float)
            out = f[:, 2] == label
            diff = z[~out, None] - z[out]
            scores.append(np.mean((diff > 0) + .5*(diff == 0)))
        auc.append(np.mean(scores))
        print(name, d, counts(day), "rank", auc[-1],
              "omit", rates(counts(a[a[:, 0] != d])))
    print(name, "date means", np.mean(daily, axis=0), "rank", np.mean(auc))
    for label in sorted(set(a[:, 1])):
        fold = a[a[:, 1] == label]
        print(name, "removed", label, counts(fold))


audit("profile", np.c_[g["rhythm"], p["profile"]])
audit("rhythm", g["rhythm"])
