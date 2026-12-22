"""Rebuild the synthetic pairs with integer masks and vectorized distances."""
from collections import defaultdict
from datetime import date
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import csv
import sys

import numpy as np

MASK = [[j for j in range(6) if b & (1 << j)]
        for b in range(64) if b.bit_count() == 3]
MASK.sort()


def reconstruct(file, dom):
    digest = ('53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45' if dom
              else '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf')
    if sha256(Path(file).read_bytes()).hexdigest() != digest:
        raise ValueError('Version mismatch')
    kept, vectors = defaultdict(list), defaultdict(list)
    with open(file, encoding='utf-8-sig') as f:
        rows = csv.reader(f)
        keys = {k.lower(): j for j, k in enumerate(next(rows))}
        for i, row in enumerate(rows, 2):
            if row[keys['nclicks']] != '5':
                continue
            stamp = row[keys['date']]
            if dom:
                if int(row[keys['codanum2018']]) > 4930:
                    continue
                d = date(*reversed(list(map(int, stamp.split('/')))))
                t = row[keys['codatype']]
                required = (t, row[keys['unit']])
            else:
                try:
                    d = date(*map(int, stamp.split('-')))
                except (TypeError, ValueError):
                    continue
                if row[keys['year']] != str(d.year):
                    continue
                t = row[keys['coda_type']]
                required = (t, row[keys['clan_name']], row[keys['loc']])
            if 'NOISE' in t or any(z in ('', '#N/A', 'NA', 'UNK', 'unclassified') for z in required):
                continue
            g = np.array([round(Fraction(row[keys['ici'+str(k)]])*1000000)
                          for k in range(1, 5)], dtype=np.int64)
            if g.min() <= 0 or (vectors[d] and
                                np.any(np.max(abs(g - np.array(vectors[d])), axis=1) < 2000)):
                continue
            kept[d].append((i, t, g))
            vectors[d].append(g)
    return kept


def classify(g, h, shift, centers, names):
    starts = np.array([0, shift])
    ends = starts + np.array([sum(g), sum(h)])
    pool = np.sort((np.cumsum([g, h], axis=1)[:, :-1] + starts[:, None]).ravel())
    # Bitwise complements are in reverse lexicographic order.
    middle = np.stack([pool[MASK], pool[MASK[::-1]]], axis=1)
    edges = np.broadcast_to(np.stack([starts, ends], axis=-1), (20, 2, 2))
    v = np.diff(np.concatenate([edges[:, :, :1], middle, edges[:, :, 1:]], axis=2), axis=2)
    v = v[v.min(axis=(1, 2)) > 0]
    cost = ((v[:, :, None] - centers)**2).sum(axis=3)
    joint = cost[:, 0, :, None] + cost[:, 1, None, :]
    one = np.unravel_index(joint.min(axis=0).argmin(), joint.shape[1:])
    k = ((4*v - (ends-starts)[None, :, None])**2).sum(axis=(1, 2)).argmin()
    regular = cost[k].argmin(axis=1)
    known = ((np.array([g, h])[:, None] - centers)**2).sum(axis=2).argmin(axis=1)
    durations = abs((ends-starts)[:, None] - centers.sum(axis=1)).argmin(axis=1)
    for sigma in (10, 25, 50):
        mass = np.exp((joint.min()-joint)/(2000000*sigma**2)).sum(axis=0)
        best = np.unravel_index(mass.round(12).argmax(), mass.shape)
        yield sigma, [names[k] for pair in (best, one, regular, known, durations) for k in pair]


for file, source, cutoff in zip(sys.argv[1:], ('S01', 'S02'), (2010, 2000)):
    inputs = reconstruct(file, source == 'S01')
    train = defaultdict(list)
    for day, cells in inputs.items():
        if day.year < cutoff:
            for _, t, g in cells:
                train[t].append((day, g))
    labels = sorted(t for t, x in train.items() if len(x) >= 5 and len({d for d, _ in x}) >= 2)
    library = np.stack([np.rint(np.mean([g for _, g in train[t]], axis=0))
                        for t in labels]).astype(np.int64)
    for day in sorted(inputs):
        if day.year < cutoff:
            continue
        rows = [row for row in inputs[day] if row[1] in labels]
        for k in range(1, len(rows), 2):
            i, a, g = rows[k-1]
            j, b, h = rows[k]
            for mode, shift in [('delay', 50000), ('aligned', g[0]-h[0])]:
                if shift < sum(g):
                    for scale, predictions in classify(g, h, shift, library, labels):
                        print('case', source, day, i, j, mode, scale, a, b, *predictions)
