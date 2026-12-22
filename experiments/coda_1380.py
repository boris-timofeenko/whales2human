"""T-1380. Late gaps versus backward heading steps on reused tag clocks."""
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.spatial import cKDTree

S = 10**9


def build(api, data, day, b, mode):
    left, right, cs = api['PAIRS'][day]
    clock = {day+left: 0, day+right: (cs+100*int(mode.get('shift', 0)))*10**7}
    a, = clock.keys()-{b}
    x, y = [data[k][0]+clock[k] for k in (a, b)]
    grid = np.arange((max(x[0], y[0])+S-1)//S+60, min(x[-1], y[-1])//S-7)
    t = grid[api['signals'](x, grid-1)[0]]
    drop = int('drop' in mode)
    ix = y.searchsorted(t*S, 'right')-1-drop
    intervals = np.diff(y[np.maximum(0, ix[:, None]+np.arange(-4, 1))])
    age = t*S-y[ix]
    late = ((ix >= 4) & (age < 7*S) & (age > 1.5*np.median(intervals, axis=1)) &
            (intervals.min(1) >= S//5) & (intervals.max(1) <= 3*S//2))
    times = t[late]
    keep = [not api['copies'](x, y[:j+1], q) for q, j in zip(times, ix[late])]
    q = times if 'all' in mode else times[keep]
    ta, tb = [api['bins'](data[k][1], clock[k], q) for k in (a, b)]
    shared, va = api['history'](ta)
    own, vb = api['history'](tb)
    valid = va & vb
    for tag in (ta, tb):
        valid &= (abs(tag[1][:, :20]) <= 60).all(1)
    step = (np.diff(tb[2][:, 16:28])+180) % 360 - 180
    turn = ((step[:, :3] > 0).all(1) | (step[:, :3] < 0).all(1))
    history = valid & turn
    future = np.isfinite(tb[2][:, 20:28]).all(1) & (abs(tb[1][:, 20:28]) <= 60).all(1)
    cue, false = [api['signals'](x, q-lag)[2] for lag in (1, 31)]
    use = history & future
    print('flow', b, len(grid), len(t), len(times), len(q), valid.sum(),
          *[int((sel & flag).sum()) for sel in (history & ~future, use) for flag in (cue, ~cue)])
    pos = y.searchsorted(q*S, 'right')
    j = pos-1-drop
    widths = np.diff(y[j[:, None]+np.arange(-4, 1)])/S
    med = np.median(widths, axis=1)
    count = j+1-y.searchsorted((q-10)*S, 'right')
    own += [step[:, 0]/10, count/10, med, (q-y[j]/S)/med, widths[:, -1]/med]
    i = x.searchsorted((q-1)*S, 'right')-1
    g = np.diff(x[i[:, None]+np.arange(-4, 1)])/S
    shared += [np.median(g, axis=1), (x.searchsorted((q-8)*S, 'right')-
                                      x.searchsorted((q-20)*S, 'right'))/12]
    features = np.column_stack(own+shared)
    reverse = step[:, 3:]*np.sign(step[:, 2:3]) <= -3
    first = np.where(reverse.any(1), reverse.argmax(1)+1, 9)

    def outcome(skip=0, tie=False):
        delay = np.minimum(9*S, np.append(y, y[-1]+10*S)[pos+skip]-q*S)
        delay = np.where(delay <= 8*S, delay, 9*S)
        if tie:
            delay = (delay+S-1)//S*S
        return np.select([first*S < delay, first*S > delay, first < 9], [0, 1, 2], 3)

    meta = np.column_stack((q, cue, false, first, y[pos]-q*S, outcome(),
                            outcome(tie=True), outcome(skip=1))).astype(int)
    return meta[use], features[use]


def votes(test, train):
    p = np.ones((len(test), 4))
    for x, y in train:
        d, j = cKDTree(x).query(test, k=13, p=1)
        for i in np.flatnonzero(d[:, 11] == d[:, 12]):
            j[i] = np.argsort(abs(test[i]-x).sum(1), kind='stable')[:13]
        p += np.eye(4)[y[j[:, :12]]].sum(1)
    return p/28


def errors(meta, shared, own):
    update = .95*shared+.05*np.eye(4)[0]
    opposite = .95*shared+.05*np.eye(4)[1]
    def loss(p, col=5):
        return ((p-np.eye(4)[meta[:, col]])**2).sum(1)
    gain = loss(shared)-loss(update)
    return np.column_stack((loss(update), loss(shared), loss(own), loss(opposite),
                            gain*(meta[:, 1]-meta[:, 2]),
                            loss(shared, 6)-loss(update, 6),
                            loss(shared, 7)-loss(update, 7)))


def run(api, data, extract, predict, score):
    for label, mode in [('base', {}), ('early', {'shift': -1}), ('late', {'shift': 1}),
                        ('drop', {'drop': True}), ('all', {'all': True})]:
        print('run', label)
        bank, averages = {}, []
        for day, (left, right, _) in api['PAIRS'].items():
            for b in (day+left, day+right):
                bank[b] = extract(api, data, day, b, mode)
        for day in api['PAIRS']:
            train = {}
            for d in api['PAIRS'].keys()-{day}:
                items = [bank[b] for b in sorted(bank) if b.startswith(d)]
                train[d] = (np.vstack([x for _, x in items]), np.hstack([m[:, 5] for m, _ in items]))
                assert len(train[d][0]) >= 13
            combined = []
            for b in sorted(k for k in bank if k.startswith(day)):
                meta, x = bank[b]
                def predict_with(n):
                    return predict(x[:, :n], [(a[:, :n], y) for a, y in train.values()])
                s, own = predict_with(None), predict_with(11)
                loss = score(meta, s, own)
                next_time = -1
                spaced = np.zeros(len(meta), int)
                for i, row in enumerate(meta):
                    if row[1] and row[0] >= next_time:
                        next_time = row[0]+8
                        spaced[i] = 1
                    print('case', label, b, *row, spaced[i], *np.rint(np.r_[s[i], own[i]]*28).astype(int),
                          *(f'{v:.9f}' for v in loss[i, :4]))
                cue = meta[:, 1] > 0
                print('direction', label, b, cue.sum(), *np.bincount(meta[cue, 5], minlength=4))
                combined.append((meta, loss, spaced))
            meta, loss, spaced = map(np.concatenate, zip(*combined))
            cue = meta[:, 1] > 0
            union = cue | (meta[:, 2] > 0)
            selected = spaced > 0
            gain = loss[:, 1]-loss[:, 0]
            values = [*loss[cue, :4].mean(0), loss[union, 4].mean(), gain[selected].mean(),
                      *loss[cue, 5:].mean(0)]
            print('day', label, day, len(meta), cue.sum(), *np.bincount(meta[cue, 5], minlength=4),
                  union.sum(), selected.sum(), *(f'{v:.8f}' for v in values))
            averages.append(values)
        print('mean', label, *(f'{v:.8f}' for v in np.mean(averages, axis=0)))


if __name__ == '__main__':
    loader = runpy.run_path(sys.argv[1])
    run(loader, loader['load'](*map(Path, sys.argv[2:])), build, votes, errors)
