"""Later falsifiers, including the first use of P and the final combined rule."""

from functools import lru_cache

import numpy as np
from calls import read_exact


def relocate(first, third, second, ctr):
    return int(abs(int(first) * int(second) - int(ctr) * 10 * int(third)) > 300000 * int(third))


class Variants:
    def __init__(self, model, path):
        self.model = model
        self.c = c = model.design.c
        # All intervals of P and of A here are already over by B1.
        raw = read_exact(path)
        byid = {v.row: v for seq in raw.values() for v in seq}
        self.A2 = np.array([byid[q.a.row].gap(2) for q in c.all])
        self.P1 = np.array([byid[q.p.row].gap(1) for q in c.all])
        self.P2 = np.array([byid[q.p.row].gap(2) for q in c.all])
        self.hist = lru_cache(maxsize=24)(self.hist)

    def hist(self, ii, t):
        c = self.c
        r = np.zeros((len(ii), 4), int)
        for j, i in enumerate(ii):
            for first, second in c.prior[i]:
                u = relocate(c.B[i], first, second, t[j])
                y = int(5 * max(first, second) >= 6 * min(first, second))
                r[j, 2 * y] += 1
                r[j, 2 * y + 1] += u
        return r.T

    def add(self, dates):
        c = self.c
        predict, info = self.model.fit(dates)
        avail = np.flatnonzero(~np.isin(c.dates, dates))
        donor_x = np.zeros(len(c.dates), dtype=np.int64)
        donor_x[avail] = self.model.design.basis(dates, avail)["x"]
        weights = info["weights"]["stack"]
        assert (
            sum(w for k, w in weights.items() if k not in ("base", "q25", "abs_step", "rel_step"))
            < 1e-10
        )

        def issue(z, src=None, shift="all"):
            ii = z["ii"]
            keys = ii if src is None else src
            f = predict(z, src, shift)
            initial = set(f)
            assert len(initial) == 42
            p = f["base"]
            u = f["flag"]
            H = np.where((c.H[ii] >= 0) & (c.H[keys] >= 0), c.H[keys], -1)
            n = z["n"]
            h = z["hrel"]
            t = z["t"]
            q = z["q"]
            delta = z["delta"]
            active = np.sign(delta) * (donor_x[keys] if src is not None else z["x"]) >= z["cut"]
            cap = np.clip(p + delta, 0.0, 1.0) - p
            a = np.mean(np.sign(delta[:, None]) * z["dev"] >= z["cut"][:, None], axis=1)
            f["trigger"] = p + cap * active

            def new(v, action):
                return v + action * (np.clip(v + cap, 0, 1) - v)

            def blend(action):
                return (
                    weights["base"] * p
                    + weights["q25"] * q
                    + weights["abs_step"] * new(z["habs"], action)
                    + weights["rel_step"] * new(h, action)
                )

            f["stack_drop"] = blend(0)
            f["stack_peer"] = blend(a)
            f["stack_trigger"] = blend(active)
            f["rel_peer"] = new(h, a)
            f["rel_3_peer"] = new(f["rel_3"], a)
            f["rel_3_trigger"] = new(f["rel_3"], active)
            f["rel_trigger"] = new(h, active)
            f["M_off"] = np.where(u == 1, p, h)
            f["M_on"] = np.where(u == 1, h, p)
            f["H_off"] = np.where(H == 1, p, h)
            f["H_on"] = np.where(H == 1, h, p)

            def move(first, second, opening=c.B[ii]):
                return (np.abs(opening * second - 10 * t * first) > 300000 * first).astype(float)

            f["repeat"] = (5 * p + (np.abs(c.B[ii] - 10 * t) > 300000)) / (5 + 1)
            f["previous"] = (5 * p + move(self.P1[ii], self.P2[ii])) / (5 + 1)
            f["add_A"] = (h * (5 + n) + move(c.A[keys], self.A2[keys])) / (6 + n)
            f["add_P"] = (h * (5 + n) + move(self.P1[ii], self.P2[ii])) / (6 + n)
            f["add_identity"] = (h * (5 + n) + (np.abs(c.B[ii] - 10 * t) > 300000)) / (6 + n)
            n0, k0, n1, k1 = self.hist(tuple(ii.tolist()), tuple(t.tolist()))
            assert (
                np.array_equal(n0 + n1, n) and np.max(abs((k0 + k1 + 5 * p) / (n + 5) - h)) < 1e-14
            )
            v0 = (k0 + 5 * p) / (n0 + 5)
            v1 = (k1 + 5 * p) / (n1 + 5)
            r = z["r"]
            f["switch_B"] = v0 + (v1 - v0) * r
            f["switch_M"] = v0 + (v1 - v0) * (0.9 * r + 0.1 * u)
            if src is None:
                for x, y in [
                    ("trigger", "step"),
                    ("stack_trigger", "stack"),
                    ("rel_trigger", "rel_step"),
                    ("rel_3_trigger", "rel_3_step"),
                ]:
                    assert np.max(abs(f[x] - f[y])) < 1.0e-12
            # Final family adds the single most recent shape C. For all three
            # stages, rotate the two A intervals together or shift the trigger.
            M = u
            s = f["step"]
            C = move(self.P1[ii], self.P2[ii])
            C_us = move(c.F[ii, 1] * 10, c.F[ii, 2] * 10, c.F[ii, 0] * 10)
            A = move(c.A[keys], self.A2[keys])
            C_abs = np.abs(self.P2[ii] - 10 * t) > 300000
            C_flat = np.abs(c.B[ii] - 10 * t) > 300000
            P = (5 * p + C) / 6
            PS = (5 * s + C) / 6
            pt = (5 * f["trigger"] + C) / 6
            flag = np.where(M > 0, P, PS)
            opposite = np.where(M > 0, PS, P)
            out = dict(
                p=p,
                s=s,
                P=P,
                PS=PS,
                PS_trigger=pt,
                PS_peer=(5 * f["peer_step"] + C) / 6,
                P_10=0.9 * p + 0.1 * C,
                PS_10=0.9 * s + 0.1 * C,
                P_us=(5 * p + C_us) / 6,
                PS_us=(5 * s + C_us) / 6,
                PS_M=0.9 * PS + 0.1 * M,
                PS_Mready=np.where(c.Mok[ii], 0.9 * PS + 0.1 * M, PS),
                PS_H=np.where(H >= 0, 0.9 * PS + 0.1 * H, PS),
                PB=(5 * f["bridge"] + C) / 6,
                PS_unless_M=flag,
                PS_if_M=opposite,
                PS_unless_H=np.where(H == 1, P, PS),
                PS_if_H=np.where(H == 1, PS, P),
                A=(5 * p + A) / 6,
                constant_tempo=(5 * p + C_flat) / 6,
                prior_time=(5 * p + C_abs) / 6,
            )
            assert all(np.isfinite(v).all() and v.min() >= 0 and v.max() <= 1 for v in out.values())

            all_rules = {("1." if k in initial else "2.") + k: val for k, val in f.items()}
            all_rules.update({"3." + k: val for k, val in out.items()})
            return all_rules

        return issue
