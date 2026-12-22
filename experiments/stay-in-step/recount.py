"""Second calculation of both chance levels with plain loops. Minute records come from ../hunt-together/recount.py, which shares
no code with hunt_together.py. The same agent wrote all of it. recount.py clall.txt"""
import contextlib
import io
import random
import sys
from math import isnan
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "hunt-together"))
with contextlib.redirect_stdout(io.StringIO()):
    import recount as r  # noqa: E402


def parts(x):
    """[hunt minutes, pause] in order, and the silent minutes before the first hunt."""
    first = x.index(1)
    out, run, zeros = [], [], 0
    for v in x[first:]:
        if v:
            if zeros > 5:
                out.append([run, zeros])
                run = []
            else:
                run += [0] * zeros
            run.append(1)
            zeros = 0
        else:
            zeros += 1
    return first, out + [[run, zeros]]


def mixed(x, rnd, keep):
    first, c = parts(x)
    body, last = c[:-1], c[-1]
    new, box = [], []

    def empty(rest):
        hunts, pauses = [q[0] for q in box], [q[1] for q in box]
        rnd.shuffle(hunts)
        if rest:
            tail = pauses.pop()
            rnd.shuffle(pauses)
            pauses.append(tail)
        else:
            rnd.shuffle(pauses)
        new.extend(zip(hunts, pauses))
        box.clear()

    for q in body:
        box.append(q)
        if keep and q[1] > 25:
            empty(True)
    empty(False)
    y = [0] * first
    for hunt, pause in [*new, last]:
        y += hunt + [0] * pause
    return (y + [0] * len(x))[:len(x)]


D = {d: [q for q in (r.build(d, k, p) for k, p in enumerate(v)) if q] for d, v in r.DATES["near"].items()}


def total(rnd=None, keep=False):
    rows = []
    for v in D.values():
        c = []
        for rec, s, e, clear in v:
            q = [(lo, mixed(x, rnd, keep)) for lo, x in rec] if rnd else rec
            c.append(r.corr((q, s, e, clear), True, (0, 0)))
        c = [q for q in c if not isnan(q)]
        if c:
            rows.append(sum(c) / len(c))
    return sum(rows) / len(rows)


rnd, got = random.Random(11), total()
for name, keep in (("first start kept", False), ("starts after rests kept too", True)):
    n = [total(rnd, keep) for _ in range(500)]
    print(f"{name:28s} {got:+.3f}, other orders {sum(n) / len(n):+.3f}, as high in {sum(q >= got for q in n)} of 500")
