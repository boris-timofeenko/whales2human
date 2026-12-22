"""Chronological rival-day veto. Python 3.10+, standard library."""
from collections import defaultdict, Counter
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from name_or_abstain import select


def center(xs):
    return tuple(map(median, zip(*xs)))


def distance(x, y):
    return sum(abs(a-b) for a, b in zip(x[:4], y[:4])) + .5*abs(x[4]-y[4])


def match(xs, history):
    refs = {i: center([center(calls) for calls in days.values()])
            for i, days in history.items() if sum(map(len, days.values())) >= 3}
    if len(xs) < 3 or len(refs) < 2:
        return None

    def rank(x):
        return sorted((distance(x, ref), i) for i, ref in refs.items())[:2]

    q = center(xs)
    (d, winner), (second, _) = rank(q)
    votes = sum(i == winner and b-a > 1e-12
                for (a, i), (b, _) in map(rank, xs))
    accepted = (second-d > 1e-12 and d <= .10 and 3*d <= 2*second
                and 3*votes >= 2*len(xs))
    rival, other, date = min((distance(q, center(calls)), i, day)
                             for i, days in history.items() if i != winner
                             for day, calls in days.items())
    return dict(base=winner if accepted else None, d=d, rival=rival,
                other=other, day=date, votes=votes, second=second)


def replay(days):
    library = defaultdict(lambda: defaultdict(dict))
    for date in sorted(days):
        for (u, k, w), xs in sorted(days[date].items()):
            hist = library[u, k]
            eligible = {i for i, h in hist.items() if sum(map(len, h.values())) >= 3}
            if len(xs) < 3 or len(eligible) < 2:
                continue
            panels = ['return' if w in eligible else 'absent']
            if w in eligible and len(eligible) >= 3:
                panels.append('forced')
            for panel in panels:
                view = {i: h for i, h in hist.items() if panel != 'forced' or i != w}
                yield dict(date=date, unit=u, kind=k, truth=w, n=len(xs),
                           panel=panel, **match(xs, view))
        for (u, k, w), xs in days[date].items():
            library[u, k][w][date] = xs


def accept(row, ratio):
    return row['base'] and (ratio is None or row['d'] <= ratio*row['rival'])


def report(tag, rows, ratio=2/3):
    for panel in ('natural', 'return', 'absent', 'forced'):
        pool = [r for r in rows if (r['panel'] != 'forced' if panel == 'natural'
                                   else r['panel'] == panel)]
        chosen = [r for r in pool if accept(r, ratio)]
        budget = sorted((r for r in pool if r['base']), key=lambda r: r['d'])[:len(chosen)]
        hits = sum(r['truth'] == r['base'] for r in chosen)
        matched = sum(r['truth'] == r['base'] for r in budget)
        print(tag, panel, len(pool), len({r['date'] for r in pool}),
              len({r['unit'] for r in pool}), hits, len(chosen)-hits,
              len(pool)-len(chosen), matched, len(budget)-matched)


if __name__ == '__main__':
    days = select(Path(sys.argv[1]))
    rows = list(replay(days))
    print('dates bundles calls', len(days), sum(map(len, days.values())),
          sum(len(xs) for d in days.values() for xs in d.values()))
    print('panel counts', Counter(r['panel'] for r in rows))
    print('run panel n dates units hits errors withheld matched_hits matched_errors')
    for label, ratio in [('base', None), ('veto', 2/3), ('parity', 1), ('half', .5)]:
        report(label, rows, ratio)
    print('trial', *rows[0], 'accepted')
    for r in rows:
        print('trial', *r.values(), bool(accept(r, 2/3)))
    for date in sorted(days):
        prefix = {d: x for d, x in days.items() if d <= date}
        assert list(replay(prefix)) == [r for r in rows if r['date'] <= date]
        reduced = {d: x for d, x in days.items() if d != date}
        report(date, list(replay(reduced)))
