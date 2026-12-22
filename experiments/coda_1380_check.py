"""T-1380. Alternative window construction, crossing, vote and loss calculations."""
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.spatial.distance import cdist

S = 10**9


def window(api, data, day, b, mode):
    other = api['other']
    l, r, delta = api['PAIRS'][day]
    offset = {day+l: 0, day+r: delta+100*mode.get('shift', 0)}
    a = next(k for k in offset if k != b)
    u, v = [data[k][0]+offset[k]*10**7 for k in (a, b)]
    grid = np.arange(max(u[0], v[0])//S, min(u[-1], v[-1])//S+1)
    grid = grid[((grid-60)*S >= max(u[0], v[0])) & ((grid+8)*S <= min(u[-1], v[-1]))]
    t = grid[other['triggers'](u, grid-1) != 0]
    ends = np.searchsorted(v, t*S+1)-int('drop' in mode)
    g = np.diff(v)
    valid = np.flatnonzero((g >= 200000000) & (g <= 1500000000))
    eligible = np.logical_and.reduce([np.isin(ends-d, valid) for d in (2, 3, 4, 5)])
    width = np.sort(np.stack([g[ends-d] for d in (2, 3, 4, 5)]), axis=0)
    lag = t*S-v[ends-1]
    eligible &= (lag < 7*S) & (4*lag > 3*(width[1]+width[2])) & (ends >= 5)
    q = t[eligible]
    if 'all' not in mode:
        q = np.array([s for s, n in zip(q, ends[eligible]) if not other['common'](u, v[:n], s)])
    A, B = [other['seconds'](data[k][1], offset[k], q) for k in (a, b)]
    use = other['valid'](*A) & other['valid'](*B)
    use &= (np.max(abs(A[1][:, :20]), axis=1) <= 60) & (np.max(abs(B[1][:, :28]), axis=1) <= 60)
    heading = np.unwrap(B[2][:, 16:28], period=360)
    use &= np.isfinite(heading).all(1)
    direction = np.sign(heading[:, 1]-heading[:, 0])
    advance = heading*direction[:, None]
    use &= (advance[:, 1] > advance[:, 0]) & (advance[:, 2] > advance[:, 1]) & (advance[:, 3] > advance[:, 2])
    step = np.full(len(q), 9)
    for i in range(8, 0, -1):
        step[advance[:, i+3]+3 <= advance[:, i+2]] = i
    following = np.searchsorted(v, q*S+1)
    j = following-int('drop' in mode)
    times = np.append(v, v[-1]+30*S)
    def result(skip=0, collapse=False):
        answer = []
        for s, d, e in zip(q, step, times[following+skip]):
            if e > (s+8)*S:
                answer.append(3 if d > 8 else 0)
            elif d == 9 or e <= (s+d-1)*S:
                answer.append(1)
            elif e > (s+d)*S:
                answer.append(0)
            else:
                answer.append(2 if collapse or e == (s+d)*S else 1)
        return answer
    flags = [other['triggers'](u, q-d) == 2 for d in (1, 31)]
    rows = np.stack([q, *flags, step, v[following]-q*S, result(),
                     result(collapse=True), result(1)], axis=1)
    i = np.searchsorted(u, (q-1)*S+1)
    def median(y, p):
        w = np.diff(y[p[:, None]-np.arange(5, 0, -1)])
        return np.sort(w, axis=1)[:, 1:3].sum(1)/(2*S)
    m = median(v, j)
    count = j-np.searchsorted(v, (q-10)*S+1)
    extra = np.searchsorted(u, (q-8)*S+1)-np.searchsorted(u, (q-20)*S+1)
    features = other['posture'](*B)+[(heading[:, 1]-heading[:, 0])/10, count/10, m,
                                     (q*S-v[j-1])/S/m, (v[j-1]-v[j-2])/S/m]
    features += other['posture'](*A)+[median(u, i), extra/12]
    return rows[use], np.stack(features, axis=1)[use]


def full(test, training):
    mass = np.ones((len(test), 4))
    for x, y in training:
        for i in range(0, len(test), 96):
            distance = cdist(test[i:i+96], x, 'cityblock')
            limit = np.partition(distance, 11, axis=1)[:, 11:12]
            equal = distance == limit
            closer = distance < limit
            mask = closer | (equal & (equal.cumsum(1) <= 12-closer.sum(1, keepdims=True)))
            votes = y[np.nonzero(mask)[1]].reshape(len(mask), 12)
            for k in range(4):
                mass[i:i+len(mask), k] += (votes == k).sum(1)
    return mass/28


def losses(meta, shared, own):
    def cost(p, k):
        return 1+(p*p).sum(1)-2*p[np.arange(len(p)), meta[:, k]]
    z = shared*19/20
    opposite = z.copy()
    z[:, 0] += 1/20
    opposite[:, 1] += 1/20
    def gain(k):
        return cost(shared, k)-cost(z, k)
    return np.stack((cost(z, 5), cost(shared, 5), cost(own, 5), cost(opposite, 5),
                     np.where(meta[:, 1], gain(5), 0)-np.where(meta[:, 2], gain(5), 0),
                     gain(6), gain(7)), axis=1)


if __name__ == '__main__':
    methods = runpy.run_path(sys.argv[1])
    folder = Path(sys.argv[2])
    api = runpy.run_path(str(folder/'coda_1219.py'))
    api['other'] = runpy.run_path(str(folder/'coda_1219_check.py'))
    methods['run'](api, api['load'](*map(Path, sys.argv[3:])), window, full, losses)
