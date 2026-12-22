"""Sensitivity of window occupancy to two sets of printed tag starts."""
from bisect import bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import file_digest
from itertools import permutations
from pathlib import Path
import sys

S = 10**9
SPAN = 90*S
# SWSS Year 1 Table 3.2.4 in placement order, then Madsen et al. Table I.
CLOCKS = (dict(a=614, b=628, c=633), dict(a=613, b=628, c=634))
PIN = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'


def read(path):
    with path.open('rb') as f:
        if file_digest(f, 'sha256').hexdigest() != PIN:
            raise ValueError('Expected S429C clall.txt')
    tags = {f'"sw02_{k}"': k for k in ('239a', '239b', '254a', '254b', '254c')}
    raw = defaultdict(list)
    with path.open() as f:
        next(f)
        for line in f:
            _, time, tag, _ = line.split()
            if tag in tags:
                t = Decimal(time)
                if t.is_finite() and t >= 0:
                    raw[tags[tag]].append(round(t*S))
    marks = {}
    for k in sorted(raw):
        v = sorted(set(raw[k]))
        print('extent', k, len(raw[k]), len(v), v[0], v[-1], v[-1]-v[0])
        if k.startswith('254'):
            marks[k[-1]] = v
    return marks


def candidates(x):
    gaps = [b-a for a, b in zip(x, x[1:])]
    return [x[i] for i in range(4, len(gaps))
            if gaps[i] > 2*S and min(gaps[i-4:i]) >= S//5 and max(gaps[i-4:i]) <= 3*S//2]


def delay(times, q):
    j = bisect_right(times, q)
    return times[j]-q if j < len(times) else -1


def compare(marks, events, a, b, perturb, outside, clocks):
    offsets = [((s[b]-s[a])*60+perturb)*S for s in clocks]
    first = marks[b][0]+max(offsets)
    last = marks[b][-1]+min(offsets)
    counts = Counter()
    examples = {}
    for t in events[a]:
        if t < first or t+SPAN > last:
            continue
        if outside and any(t <= (860-s[a])*60*S and t+SPAN >= (736-s[a])*60*S
                           for s in clocks):
            continue
        dt = [delay(events[b], t-d) for d in offsets]
        f, m = [0 < x <= SPAN for x in dt]
        counts[f, m] += 1
        if f != m:
            examples.setdefault(f, (t, *dt))
    cells = [counts[k] for k in ((True, True), (True, False), (False, True), (False, False))]
    return [len(events[a]), sum(cells), *cells], examples


if __name__ == '__main__':
    marks = read(Path(sys.argv[1]))
    events = {k: candidates(v) for k, v in marks.items()}
    shifted = tuple({k: t+300 for k, t in s.items()} for s in CLOCKS)
    assert delay([0, SPAN+1], 0) > SPAN and delay([SPAN], 0) == SPAN
    for mode, delta in [('base', 0), ('early', -30), ('late', 30), ('outside', 0)]:
        total = Counter()
        for a, b in permutations('abc', 2):
            cells, examples = compare(marks, events, a, b, delta, mode == 'outside', CLOCKS)
            print('pair', mode, a, b, *cells)
            if mode == 'base':
                assert compare(marks, events, a, b, 0, False, shifted) == (cells, examples)
                for field, row in examples.items():
                    print('example', a, b, 'field' if field else 'article', *row)
            total.update(dict(enumerate(cells)))
        print('sum', mode, *(total[i] for i in range(1, 6)))
