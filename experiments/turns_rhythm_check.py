"""Recount after turns_rhythm.py --details with decimal intervals and a second pressure reader."""
from collections import Counter
from decimal import Decimal as D
from itertools import pairwise
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
check = run_path(str(HERE/'turns_onset_check.py'))
old = check['old']


def triples(raw, records):
    take = {}
    counts = Counter(r['Tag'] for r in raw.values())
    for tag in sorted(counts, key=lambda x: (-counts[x], x)):
        take.setdefault(next(r['day'] for r in raw.values() if r['Tag'] == tag), tag)
    for (tag, rec), group in records.items():
        if tag not in take.values() or rec == raw[2177]['REC']:
            continue
        times = Counter(raw[i]['t'] for i in group)
        run = []
        for j, i in enumerate(group):
            r = raw[i]
            if (r['n'] != 5 or not r['valid'] or not r['Focal'] or r['dual_credit'] != '0'
                    or r['motion'] != 'ok' or times[r['t']] != 1
                    or abs(r['length']-D(r['Duration'])) > D('0.0001')):
                run.clear()
                continue
            if run and (raw[run[-1]]['end'] > r['t'] or raw[run[-1]]['t']+10 < r['t']):
                run.clear()
            run = run[-2:] + [i]
            if len(run) == 3 and (j+1 == len(group) or r['end'] <= raw[group[j+1]]['t']):
                a, b, c = [raw[k]['Whale'] for k in run]
                if a != b and b == c:
                    yield tuple(run)


def compare(raw, row, data):
    ids = row['rows']
    assert row['rec'] == raw[ids[-1]]['REC']
    assert row['counts'] == [raw[i]['n'] for i in ids]
    assert all(abs(float(raw[j]['t']-raw[i]['end'])-v) < 1e-8
               for (i,j),v in zip(pairwise(ids),row['pauses'],strict=True))
    roles = [raw[i]['Whale'] for i in ids]
    assert row['code'] == ''.join('A' if v == roles[0] else 'B' for v in roles)
    m = row['metric']
    assert bool(m) == all(raw[i]['n']==5 for i in ids[-3:])
    if m:
        vectors = [raw[i]['gaps'] for i in ids[-3:]]
        ref = [raw[i]['gaps'] for i in (2175,2176,2177)]
        norm = lambda v: [g/sum(v) for g in v]
        def difference(a,b):
            return sum(abs(x-y) for x,y in zip(a,b,strict=True))
        u,v,w = vectors
        a,b,c = difference(u,v)*250, difference(v,w)*250, difference(u,w)*250
        calc = dict(cross=a, repeat=b, score=(a+b)/2, rotated=(c+b)/2,
                    shape=(difference(norm(u),norm(v))+difference(norm(v),norm(w)))*100/8)
        if ids[-1] != 2177:
            calc['direct'] = sum(difference(i,j) for i,j in zip(vectors,ref))*1000/12
            calc['direct_shape'] = sum(difference(norm(i),norm(j)) for i,j in zip(vectors,ref))*100/12
            last = raw[ids[-1]]
            assert sorted(row['interrupt']) == [i for i,x in raw.items() if x['Tag']==last['Tag']
                   and x['REC']==last['REC'] and last['t'] < x['t'] < last['end']]
        for key,value in calc.items():
            assert abs(float(value)-m[key]) < 1e-5, (ids,key,value,m[key])
        assert m['long_short'] == [all(e>l for e in v[:2] for l in v[2:]) for v in vectors]
    level, small, stable = True, True, True
    ends = [ids[-1]] + ([row['peer']] if row['peer'] else [])
    for i, trace in zip(ends,row['motion'],strict=True):
        x = raw[i]
        p = data[x['Tag']]
        base = int(x['end']*10)
        values = [sorted(p[k-4:k+1])[2] for k in range(base-50,base+201)]
        z = values[50]
        after = [y-z for y in values[50:]]
        assert trace['start']==z and trace['prior']==z-values[0]
        assert trace['peak']==max(after) and trace['depth']==after[::10]
        assert trace['change']==after[-1] and trace['span']==max(map(abs,after))
        level &= abs(values[0]-z)<=1
        small &= max(after)<3
        stable &= min(after)>=-1 and max(after)<=1
    assert row['level']==level and row['control']==(level and small)
    assert row['stable']==(level and stable)


def main(root, output):
    if not __debug__:
        raise RuntimeError('Assertions required')
    result, = [json.loads(line[6:]) for line in output.read_text().splitlines() if line.startswith('local ')]
    raw, rec, counts = old['corpus'](root/'retagged.csv')
    keys = set(triples(raw,rec))
    expected = {}
    if 'single' in result:
        expected['single'] = {k+(None,) for k in keys}
    for tol in (1,2):
        linked = old['align'](raw,counts,D(tol)/1000)
        pool = check['histories'](raw,rec,linked)
        assert (2174,2175,2176,2177,2464) in pool
        expected[f'four{tol}'] = {k for k in pool if raw[k[-2]]['REC']!=raw[2177]['REC']}
        expected[f'pair{tol}'] = {k+(j,) for k in keys if len(linked[k[-1]])==1
                                  for j in linked[k[-1]] if raw[j]['motion']=='ok'}
    expected['case'] = {(2174,2175,2176,2177,2464)}
    result['case'] = [result['case']]
    assert set(result) == set(expected)
    needed = {raw[i]['Tag'] for group in expected.values() for k in group for i in k[-2:] if i}
    data = {}
    for line in (HERE/'galapagos-ocean/extensions/tags.sha256').read_text().splitlines():
        digest, name = line.split()
        tag = 'sw'+name[5:9]
        if tag in needed:
            fs, data[tag], _, _ = check['load'](root/name,digest,tag)
            assert fs==10
    for label, rows in result.items():
        assert len(rows)==len(expected[label])
        assert {tuple(x['rows']+[x['peer']]) for x in rows}==expected[label]
        for x in rows:
            compare(raw,x,data)
        print('verified',label,len(rows),'controls',sum(x['control'] for x in rows))


if __name__ == '__main__':
    main(*map(Path,sys.argv[1:]))
