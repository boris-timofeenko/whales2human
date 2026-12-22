"""The previous coda can forecast a miss without predicting the next gap."""

from fractions import Fraction as Q
from itertools import product
from statistics import mean, median


def experiment(mode, count, sequence):
    # Units of 30 ms. The future has the same distribution given every pair.
    comparisons = []
    for x, z in product((3, 5), repeat=2):
        center = 2 * {"recent": x, "older": z, "fixed": 3}[mode] - 3
        # Think of two banks indexed by the second gap of the most recent coda.
        near = (
            [center] * 8 + [center + 2] * 7
            if count == 15
            else [center - 2, center, center, center + 2]
        )
        m = median(near)
        p = Q(sum(abs(u - m) > 1 for u in near), len(near))
        for future in sequence:
            miss = int(abs(future - m) > 1)

            def score(guess, m=m, future=future, p=p, miss=miss):
                value = (5 * p + (abs(guess - m) > 1)) / 6
                return (p - miss) ** 2 - (value - miss) ** 2, (guess - future) ** 2

            gx, ex = score(x)
            gz, ez = score(z)
            comparisons.append((gx, gz, ex, ez))
    a, b, h, k = map(mean, zip(*comparisons, strict=True))
    assert h == k
    return a, b, a - b


def check():
    for count in (4, 15):
        future = (3, 3, 7)
        a, b, d = experiment("recent", count, future)
        assert d > 0
        assert experiment("fixed", count, future)[2] == 0
        assert experiment("older", count, future)[2] == -d
        print(count, "neighbours, gains", a, b, "gap", d)
        if count == 4:
            assert (a, b, d) == (Q(1, 48), Q(1, 144), Q(1, 72))
            tail = experiment("recent", count, (3, 7))
            assert tail[2] == 0 and (5 * d + tail[2]) / 6 == Q(5, 432)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Keep assertions enabled")
    check()
