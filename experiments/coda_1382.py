"""Two interleaved five-click codas. Input times are rounded to microseconds."""
import csv
import sys
from collections import Counter, defaultdict
from datetime import date, datetime
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, combinations, pairwise, product
from math import exp, fsum
from pathlib import Path
from statistics import mean

PINS = {
    'S01': '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45',
    'S02': '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf',
}


def read(path, source):
    if sha256(path.read_bytes()).hexdigest() != PINS[source]:
        raise ValueError('Check source version')
    days, counts = defaultdict(list), Counter()
    with path.open(encoding='utf-8-sig') as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            if source == 'S01':
                if int(r['codaNUM2018']) > 4930:
                    counts['late_release'] += 1
                    continue
                d = datetime.strptime(r['Date'], '%d/%m/%Y').date()
                n, t, u = int(r['nClicks']), r['CodaType'], r['Unit']
            else:
                try:
                    d = date.fromisoformat(r['date'])
                    if str(d.year) != r['year']:
                        raise ValueError()
                except ValueError:
                    counts['date'] += 1
                    continue
                n, t, u = int(r['nclicks']), r['coda_type'], r['clan_name']
            if (n != 5 or 'NOISE' in t or
                    {u, t, r.get('loc', 'DOM')} & {'', 'NA', '#N/A', 'UNK', 'unclassified'}):
                counts['metadata'] += 1
                continue
            g = tuple(round(Decimal(r[f'ICI{i}']) * 10**6) for i in range(1, 5))
            if min(g) <= 0:
                counts['gap'] += 1
                continue
            if any(max(abs(x-y) for x, y in zip(g, h)) < 2000 for _, _, h in days[d]):
                counts['copy'] += 1
                continue
            days[d].append((line, t, g))
            counts['kept'] += 1
    print('filters', source, dict(counts))
    return days


def templates(days, split):
    examples = defaultdict(list)
    dates = defaultdict(set)
    for d in days:
        if d.year < split:
            for _, t, g in days[d]:
                dates[t].add(d)
                examples[t].append(g)
    return {t: tuple(round(mean(col)) for col in zip(*examples[t]))
            for t in sorted(examples) if len(dates[t]) >= 2 and len(examples[t]) >= 5}


def assign(g, h, offset):
    ends = sum(g), sum(h) + offset
    times = sorted([*accumulate(g[:-1]), *(offset + x for x in accumulate(h[:-1]))])
    for take in combinations(range(6), 3):
        a = [times[i] for i in take]
        b = [x for i, x in enumerate(times) if i not in take]
        x = [v-u for u, v in pairwise([0, *a, ends[0]])]
        y = [v-u for u, v in pairwise([offset, *b, ends[1]])]
        if min(x + y) > 0:
            yield take, x, y


def decode(g, h, offset, book):
    def distances(x):
        return {t: sum((u-v)**2 for u, v in zip(x, p)) for t, p in book.items()}

    def label(x):
        costs = distances(x)
        return min(book, key=costs.get)

    costs = defaultdict(list)
    uniform = []
    for take, x, y in assign(g, h, offset):
        uniform.append((sum(u*u for u in x+y), take, x, y))
        for (a, d), (b, e) in product(distances(x).items(), distances(y).items()):
            costs[a, b].append(d+e)
    best, single = min((min(v), pair) for pair, v in costs.items())
    _, _, x, y = min(uniform)
    # Diagnostic added after the planned scores to check information in the edges.
    by_duration = tuple(min(book, key=lambda t: abs(sum(book[t])-sum(q))) for q in (g, h))
    fixed = (label(x), label(y)), (label(g), label(h)), by_duration
    for scale in (10, 25, 50):
        den = 2 * (1000 * scale)**2
        weights = {pair: round(fsum(exp((best-c) / den) for c in values), 12)
                   for pair, values in costs.items()}
        yield scale, (max(weights, key=weights.get), single, *fixed)


def analyze(source, path, split):
    days = read(path, source)
    book = templates(days, split)
    print('library', source, len(book), *book)
    counts = Counter()
    scores = defaultdict(lambda: defaultdict(list))
    for d, rows in sorted(days.items()):
        print('split', source, d, 'train' if d.year < split else 'test', len(rows))
        if d.year < split:
            counts['early'] += len(rows)
            continue
        eligible = [r for r in rows if r[1] in book]
        counts['unsupported'] += len(rows)-len(eligible)
        counts['odd'] += len(eligible) % 2
        for (i, a, g), (j, b, h) in zip(eligible[::2], eligible[1::2]):
            for mode, offset in [('delay', 50000), ('aligned', g[0]-h[0])]:
                if offset >= sum(g):
                    counts['nonoverlap'] += 1
                    continue
                for scale, choices in decode(g, h, offset, book):
                    print('case', source, d, i, j, mode, scale, a, b,
                          *(v for pair in choices for v in pair))
                    row = [int(pair == (a, b)) for pair in choices]
                    row.append(int(choices[0] != choices[1]))
                    scores[mode, scale, 'all'][d].append(row)
                    if a != b:
                        scores[mode, scale, 'different'][d].append(row)
    print('counts', source, dict(counts))
    for key, items in sorted(scores.items()):
        fractions = []
        for d, v in sorted(items.items()):
            totals = list(map(sum, zip(*v)))
            print('day', source, *key, d, len(v), *totals)
            fractions.append([n/len(v) for n in totals])
        summary = list(map(mean, zip(*fractions)))
        print('mean', source, *key, len(items), sum(map(len, items.values())),
              *(f'{v:.7f}' for v in summary))
        if len(items) > 1:
            for k in (1, 2):
                diffs = [v[0]-v[k] for v in fractions]
                leave = [(sum(diffs)-z)/(len(diffs)-1) for z in diffs]
                print('omit', source, *key, k, f'{min(leave):.7f}', f'{max(leave):.7f}')


if __name__ == '__main__':
    analyze('S01', Path(sys.argv[1]), 2010)
    analyze('S02', Path(sys.argv[2]), 2000)
