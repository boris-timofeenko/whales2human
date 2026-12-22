"""Weights selected only on development dates. Full nesting for lambda selection."""

from functools import lru_cache

import numpy as np
from calls import dayweights
from features import SMALL, STACK, fixed
from scipy.optimize import minimize
from scipy.special import expit, logit

REG = (1.0, 0.1, 0.01, 0.001)
CAL = ("P", "B", "A")
MIX = dict(small=SMALL, stack=STACK)


def matrix(ff, names):
    return np.column_stack([ff[n] for n in names])


def simplex(F, y, w):
    # F rows are forecasts with one column per prediction rule.
    Q = F.T @ (F * w[:, None])
    b = F.T @ (y * w)
    n = F.shape[1]

    def obj(a):
        return a @ (Q @ a - 2 * b), 2 * (Q @ a - b)

    start = np.zeros(n)
    start[0] = 1
    result = minimize(
        obj,
        start,
        method="SLSQP",
        jac=True,
        bounds=[(0, 1)] * n,
        constraints=dict(type="eq", fun=lambda a: a.sum() - 1.0, jac=lambda a: np.ones(n)),
        options={"ftol": 1e-14, "maxiter": 2000},
    )
    a = np.maximum(0, result.x)
    a /= a.sum()
    # Refine the active face without regularizing the forecast.
    for _ in range(n + 2):
        S = np.flatnonzero(a > 1e-10)
        sizes = len(S)
        mat = np.block(
            [[Q[np.ix_(S, S)], np.ones((sizes, 1))], [np.ones((1, sizes)), np.zeros((1, 1))]]
        )
        x = np.linalg.lstsq(mat, np.r_[b[S], 1.0], rcond=1e-13)[0][:-1]
        cand = np.zeros(n)
        cand[S] = x
        if min(x) < -1.0e-9:
            break
        cand = np.maximum(0, cand)
        cand /= cand.sum()
        if obj(cand)[0] > obj(a)[0] + 1e-13:
            break
        a = cand
        grad = obj(a)[1]
        if a @ grad - min(grad) < 2.0e-11:
            break
        a[int(np.argmin(grad))] += 2.0e-9
        a /= a.sum()
    grad = obj(a)[1]
    gap = a @ grad - grad.min()
    if gap > 2e-7:
        raise RuntimeError("Unsafe mixture optimum", gap, result.message)
    return a


def covariates(c, z, f, kind, source=None, shift="all"):
    ii = z["ii"]
    offset = logit((z["k"] + 0.5) / 16)
    cols = [offset]
    if kind != "P":
        F = c.F[ii]
        b = F[:, 0]
        e = b - z["t"]
        cols.extend([np.log(F[:, j]) for j in (0, 1, 2, 4, 5)])
        cols.extend(
            (
                np.log1p(F[:, 6]),
                np.log(z["t"]),
                e / z["t"],
                np.abs(e),
                np.abs(e) > 30000,
                z["q"],
                z["r"],
                z["u"],
                z["habs"],
                z["hrel"],
                np.log1p(z["n"]),
                z["n"] >= 3,
            )
        )
    if kind == "A":
        source = ii if source is None else source
        first = source if shift in ("all", "opening") else ii
        second = source if shift in ("all", "a3") else ii
        before = source if shift in ("all", "history") else ii
        a = np.log(c.A[first] / c.B[ii])
        H = np.where((c.H[ii] >= 0) & (c.H[before] >= 0), c.H[before], -1)
        x = np.abs(c.a2[second] - z["med"]) - z["mad"]
        m = f["flag"]
        g = f["step"] - z["p"]
        cols.extend(
            (m, np.abs(a), np.sign(a), H == 1, H >= 0, x, np.abs(x), g, m * x, m * g, m * z["u"])
        )
    return np.column_stack(cols), offset


class Logistic:
    def __init__(self, raw, y, w, reg):
        X, offset = raw
        self.mu = w @ X
        v = w @ (X - self.mu) ** 2
        self.sd = np.where(v > 1e-18, np.sqrt(v), 1.0)
        A = np.column_stack([np.ones(len(y)), (X - self.mu) / self.sd])
        penalty = np.full(A.shape[1], reg)
        penalty[0] = 0.0
        beta = np.zeros(A.shape[1])

        def loss(t):
            q = offset + A @ t
            return float(w @ (np.logaddexp(0, q) - y * q) + 0.5 * (t * penalty) @ t)

        assert 0 < w @ y < 1
        for _ in range(80):
            p = expit(offset + A @ beta)
            grad = A.T @ (w * (p - y)) + penalty * beta
            if np.max(np.abs(grad)) < 5.0e-12:
                break
            H = A.T @ (A * (w * p * (1 - p))[:, None]) + np.diag(penalty)
            dx = np.linalg.solve(H, grad)
            scale = 1.0
            while (
                loss(beta - scale * dx) > loss(beta) - 0.0001 * scale * (grad @ dx) + 1e-15
                and scale > 1e-9
            ):
                scale /= 2
            beta = beta - scale * dx
        assert max(abs(grad)) < 1.0e-8
        self.beta = beta

    def score(self, raw):
        X, offset = raw
        return expit(offset + self.beta[0] + ((X - self.mu) / self.sd) @ self.beta[1:])


class Learner:
    def __init__(self, design):
        self.design = design
        self.c = design.c
        self.cv = lru_cache(None)(self.cv)
        self.fit = lru_cache(None)(self.fit)

    def cv(self, dates):
        losses = {k: np.zeros(len(REG)) for k in CAL}
        for day in dates:
            train = tuple(d for d in dates if d != day)
            a = self.design.oof(train)
            b = self.design.held(train, day)
            fa, fb = fixed(self.c, a), fixed(self.c, b)
            w = dayweights(a["day"])
            for k in CAL:
                x = covariates(self.c, a, fa, k)
                u = covariates(self.c, b, fb, k)
                for j, ll in enumerate(REG):
                    model = Logistic(x, a["y"], w, ll)
                    losses[k][j] += np.mean((model.score(u) - b["y"]) ** 2) / len(dates)
        return losses

    def fit(self, dates):
        c = self.c
        a = self.design.oof(dates)
        f = fixed(c, a)
        w = dayweights(a["day"])
        coeff = {k: simplex(matrix(f, names), a["y"], w) for k, names in MIX.items()}
        cv = self.cv(dates)
        reg = {k: REG[int(np.argmin(np.round(cv[k], 13)))] for k in CAL}
        logistic = {k: Logistic(covariates(c, a, f, k), a["y"], w, reg[k]) for k in CAL}

        def predict(z, src=None, shift="all"):
            ff = fixed(c, z, src, shift)
            for k, names in MIX.items():
                ff[k] = matrix(ff, names) @ coeff[k]
            for k in CAL:
                ff["cal_" + k] = logistic[k].score(covariates(c, z, ff, k, src, shift))
            assert all(
                np.isfinite(x).all() and np.min(x) > -1.0e-12 and np.max(x) < 1.00000000001
                for x in ff.values()
            )
            return ff

        return predict, dict(
            weights={k: dict(zip(MIX[k], v.tolist(), strict=True)) for k, v in coeff.items()},
            regularization=reg,
            losses={k: v.tolist() for k, v in cv.items()},
            step=[str(t) for t in self.design.fit(dates)],
        )
