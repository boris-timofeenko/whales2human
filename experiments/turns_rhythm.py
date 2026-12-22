"""Exploratory T01 comparison of the last three fives in window 5."""
import argparse
from collections import defaultdict
from itertools import pairwise
import json
from pathlib import Path
from runpy import run_path
from statistics import mean, median
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
on = SimpleNamespace(**run_path(str(HERE / 'turns_onset.py')))
tm = on.tm


def distances(seq):
    # The first mark can have any count in the original four-mark screen.
    if any(len(x.gaps) != 4 for x in seq):
        return None
    gaps = [[i / tm.MS for i in x.gaps] for x in seq]
    shares = [[100*g/sum(v) for g in v] for v in gaps]

    def d(x, y):
        return mean(abs(i-j) for i, j in zip(x, y, strict=True))

    def split(v):
        return (all(200 <= i <= 320 for i in v[:2]) and all(100 <= i <= 200 for i in v[2:])
                and sum(v[:2]) >= 1.4*sum(v[2:]))

    cross, repeat = (d(x, y) for x, y in pairwise(gaps))
    return dict(gaps=gaps, duration=list(map(sum, gaps)), cross=cross, repeat=repeat,
                score=(cross+repeat)/2, rotated=(d(gaps[0], gaps[2])+repeat)/2,
                shape=mean(d(x, y) for x, y in pairwise(shares)),
                long_short=[min(v[:2]) > max(v[2:]) for v in gaps],
                strict=[split(v) for v in gaps])


def contrast(x, ref, tags):
    m = x['metric']
    if not m:
        return
    pairs = list(zip(m['gaps'], ref['gaps'], strict=True))
    m['direct'] = mean(abs(a-b) for u, v in pairs for a, b in zip(u, v, strict=True))
    m['direct_shape'] = mean(100*abs(a/sum(u)-b/sum(v)) for u, v in pairs
                             for a, b in zip(u, v, strict=True))
    seq = tags[x['tag']]
    c = next(k for k in seq if k.row == x['rows'][-1])
    x['interrupt'] = [k.row for k in seq if k.rec == c.rec and c.t < k.t < c.end]


def three(tags):
    """Clean adjacent ABB triples. No filtering by movement or outcome here."""
    for day in sorted({v[0].day for v in tags.values()}):
        tag = min((k for k in tags if tags[k][0].day == day), key=lambda k: (-len(tags[k]), k))
        groups = defaultdict(list)
        for x in tags[tag]:
            groups[x.rec].append(x)
        for marks in groups.values():
            marks.sort(key=lambda x: (x.t, x.row))
            for j in range(2, len(marks)):
                a, b, c = h = marks[j-2:j+1]
                if (a.role != b.role == c.role and all(not x.exclude and len(x.gaps) == 4 for x in h)
                        and all(x.end <= y.t <= x.t + 10*tm.SEC for x, y in pairwise(h))
                        and (j+1 == len(marks) or marks[j+1].t >= c.end)):
                    yield h


def sensors(root, needed):
    manifest = HERE / 'galapagos-ocean/extensions/tags.sha256'
    for digest, name in map(str.split, manifest.read_text().splitlines()):
        tag = 'sw'+name[5:9]
        if tag in needed:
            sensor = on.mat.mat_vectors(on.mat.verified(root/name, digest), (b'p', b'fs'))
            if list(sensor['fs']) != [10]:
                raise ValueError(f'{tag} requires resampling')
            yield tag, sensor['p'][:10*(on.mat.FLAGS.get(tag, 10**8)-30)]


def motion(m, p):
    on.verify(m, p)
    trace = on.trace(m, p)
    delta = [trace[k]-trace[0] for k in range(201)]
    return dict(start=trace[0], prior=trace[0]-trace[-50], peak=max(delta),
                span=max(map(abs, delta)), change=delta[-1], depth=delta[::10])


def describe(h, peer, data):
    last = h[-1]
    roles = list(dict.fromkeys(m.role for m in h))
    movement = [motion(x, data[x.tag]) for x in ([last, peer] if peer else [last])]
    level = all(abs(x['prior']) <= 1 for x in movement)
    return dict(rows=[x.row for x in h], peer=peer.row if peer else None,
                day=last.day, rec=last.rec, tag=last.tag, end=last.end/tm.SEC,
                code=''.join('AB'[roles.index(m.role)] for m in h),
                counts=[len(x.gaps)+1 for x in h], pauses=[(y.t-x.end)/tm.SEC for x, y in pairwise(h)],
                motion=movement, metric=distances(h[-3:]), level=level,
                control=level and all(x['peak'] < 3 for x in movement),
                stable=level and all(x['span'] <= 1 for x in movement),
                shallow=all(x['start'] <= 10 for x in movement))


def summarize(label, panel, ref):
    controls = [x for x in panel if x['control']]
    compared = [x for x in controls if x['metric']]
    print(label, 'total, level, controls, stable, shallow, 555, ABB555, AABB, 19555',
          len(panel), sum(x['level'] for x in panel), len(controls),
          sum(x['stable'] for x in controls), sum(x['shallow'] for x in controls), len(compared),
          sum(x['code'].endswith('ABB') for x in compared),
          sum(x['code'] == 'AABB' for x in controls),
          sum(x['counts'] == [19, 5, 5, 5] for x in controls))
    # Connected windows share at least one source row, including by transitivity.
    groups = []
    for x in compared:
        ids = set(x['rows'])
        keep = []
        for g in groups:
            if ids & g:
                ids |= g
            else:
                keep.append(g)
        groups = keep+[ids]
    print('components by shared primary marks', len(groups))
    for name, group in [('all', compared), ('stable', [x for x in compared if x['stable']]),
                        ('same order', [x for x in compared if x['code'].endswith('ABB')]),
                        ('other dates', [x for x in compared if x['day'] != '2015-03-31'])]:
        if not group:
            continue
        print(name, 'n, REC, two-long pattern, as close, median, reordered median',
              len(group), len({x['rec'] for x in group}),
              sum(all(x['metric']['long_short']) for x in group),
              sum(x['metric']['score'] <= ref for x in group),
              *(round(median(x['metric'][k] for x in group), 4) for k in ('score', 'rotated')))
    for day in sorted({x['day'] for x in panel}):
        rows = [x for x in controls if x['day'] == day]
        print(day, len(rows), 'controls', len({x['rec'] for x in rows}), 'REC',
              'as close', sum(x['metric'] is not None and x['metric']['score'] <= ref for x in rows))
    for x in sorted(compared, key=lambda x: x['metric']['score']):
        m = x['metric']
        print(x['rows'][-1], x['code'], x['stable'], x['shallow'],
              *(round(m[k], 3) for k in ('cross', 'repeat', 'score', 'shape', 'rotated', 'direct', 'direct_shape')),
              'peak', *(round(v['peak'], 3) for v in x['motion']))


def main(root, details, paired_only):
    tags = tm.load(root/'retagged.csv')
    idx = {m.row: m for seq in tags.values() for m in seq}
    case = [idx[i] for i in range(2174, 2178)]
    end = case[-1]
    prior = [x for x in tags[end.tag] if x.rec == end.rec and x.role == end.role and
             not x.exclude and len(x.gaps) == 4 and x.end <= case[1].t <= x.t+60*tm.SEC]
    print('earlier incoming fives', [x.row for x in prior])
    print('case', distances(case[1:]))
    prior_fives = [x for x in tags[end.tag] if x.rec == end.rec and x.t < case[0].t
                   and len(x.gaps) == 4 and not x.exclude]
    print('preceding local fives, role, two-long pattern',
          [(x.row, x.role, min(x.gaps[:2]) > max(x.gaps[2:])) for x in prior_fives])
    # Post hoc context only. These earlier fives are not consecutive starts.
    print('earlier 2173 to 2175, ms', distances([idx[i] for i in (2171,2173,2175)])['repeat'])
    clean = list(three(tags))
    assert case[1:] in clean
    triples = [h for h in clean if h[-1].rec != end.rec]
    print('eligible ABB including case REC', len(clean), 'outside', len(triples))
    needed = {h[-1].tag for h in triples} if not paired_only else set()
    jobs = {}
    for tol in (2, 1):
        links = tm.links(tags, tol)
        for m in case:
            print(m.row, 'matched row, local role and offset ms',
                  [(p.row, p.role, round((p.t-m.t)/tm.MS, 4)) for p in links[m.row]])
        peers = [links[x.row][0] for x in case[1:] if len(links[x.row]) == 1]
        if len(peers) == 3 and len({x.rec for x in peers}) == 1:
            print('other view, ms', distances(peers)['score'])
        four = list(on.opportunities(tags, links))
        paired = [(h, links[h[-1].row][0]) for h in triples if len(links[h[-1].row]) == 1
                  and links[h[-1].row][0].motion]
        for h, b in four+paired:
            needed.update([h[-1].tag, b.tag])
        jobs[tol] = four, paired
    data = dict(sensors(root, needed))
    assert data.keys() == needed
    result = {}
    for tol, (four, paired) in jobs.items():
        anchor, = [describe(h, b, data) for h, b in four if h == case]
        ref = anchor['metric']['score']
        result['case'] = anchor
        outside = [describe(h, b, data) for h, b in four if h[-1].rec != end.rec]
        inside = [describe(h, b, data) for h, b in four if h[-1].rec == end.rec]
        result[f'four{tol}'] = outside
        result[f'pair{tol}'] = [describe(h, b, data) for h, b in paired]
        print('four all, level, case REC, level in case REC', len(four),
              sum(x['level'] for x in outside+inside), len(inside), sum(x['level'] for x in inside))
    if not paired_only:
        result['single'] = [describe(h, None, data) for h in triples]
    for label, panel in result.items():
        if label != 'case':
            for x in panel:
                contrast(x, anchor['metric'], tags)
            summarize(label, panel, ref)
    if details:
        print('local', json.dumps(result, allow_nan=False, separators=(',', ':')))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root', type=Path)
    cli.add_argument('--details', action='store_true')
    cli.add_argument('--paired-only', action='store_true')
    args = cli.parse_args()
    main(args.root, args.details, args.paired_only)
