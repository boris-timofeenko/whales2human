"""T-1386. Train once. Assign by frozen normalized templates at each length."""
import csv
import hashlib
import math
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path
import numpy as np

PINS = {
    'S01':'53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45',
    'S19':'9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4',
    'S28V':'0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8',
}


def source(path, key):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PINS[key]:
        raise ValueError('Input version ' + key)
    if key != 'S28V':
        with path.open(encoding='utf-8-sig') as f:
            yield from csv.DictReader(f)
        return
    with zipfile.ZipFile(path) as z:
        assert ET.fromstring(z.read('xl/workbook.xml')).findall('.//{*}sheet')[1].get('name') == 'FULL'
        strings = [''.join(x.itertext()) for x in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        name = None
        for _, row in ET.iterparse(z.open('xl/worksheets/sheet2.xml')):
            if not row.tag.endswith('}row'):
                continue
            data = {}
            for c in row:
                column = c.get('r').rstrip('0123456789')
                v = c.findtext('{*}v')
                if v:
                    data[column] = strings[int(v)] if c.get('t') == 's' else v
            row.clear()
            if name is None:
                name = data
            elif data:
                yield {name[k]:v for k,v in data.items() if k in name}


def read(path, key, prior):
    seen = defaultdict(list)
    keep, c = [], Counter()
    for r in source(path, key):
        c['raw'] += 1
        label = ''
        if key == 'S01':
            if int(r['codaNUM2018']) > 4930:
                continue
            day = datetime.strptime(r['Date'], '%d/%m/%Y').date()
            n, label = int(r['nClicks']), r['CodaType']
            if {label,r['Unit']} & {'','NA','#N/A','UNK','unclassified'} or 'NOISE' in label:
                c['metadata'] += 1
                continue
        elif key == 'S19':
            if r['recloc'] != 'CAR' or int(r['year']) > 1995:
                continue
            day = datetime.strptime(r['date'], '%m/%d/%Y').date()
            assert day.year == int(r['year'])
            n = int(r['nclicks'])
        else:
            if r.get('Year') not in ('2019','2020'):
                continue
            day = date(*[int(r[k]) for k in ('Year','Month','Day')])
            n = int(r.get('NumClicks',0))
        c['era with metadata'] += 1
        if n not in range(5,11):
            c['length'] += 1
            continue
        gaps = tuple(round(float(r.get('ICI'+str(j),0))*1e9) for j in range(1,n))
        if min(gaps) <= 0:
            c['invalid'] += 1
            continue
        if gaps in prior:
            c['training match'] += 1
            continue
        previous = seen[day,n]
        if any(all(abs(u-v)<2000000 for u,v in zip(gaps,g)) for g in previous):
            c['copy'] += 1
            continue
        previous.append(gaps)
        keep.append((day,(n,label),gaps))
    print('read',key,dict(c),len(keep))
    print('dates',key,*sorted({d for d,_,_ in keep}))
    return keep


def leading(matrix):
    w, v = np.linalg.eigh(matrix)
    if w[-1]-w[-2] > 1e-12:
        return v[:,-1]


def fit(rows):
    groups = defaultdict(list)
    for day, key, gaps in rows:
        groups[key].append((day,gaps))
    models = {}
    for key, part in sorted(groups.items()):
        if len(part)<10 or len({d for d,_ in part})<2:
            continue
        g = np.array([x for _,x in part])/1e9
        p = g/g.sum(axis=1,keepdims=True)
        avg = p.mean(axis=0)
        radius = sorted(np.linalg.norm(p-avg,axis=1))[math.ceil(.95*len(p))-1]
        C = np.cov(p.T)
        m = len(avg)
        single = np.eye(m)[np.argmax(np.diag(C))]-1/m
        adjacent = np.diff(np.eye(m),axis=0)
        alt = adjacent[np.argmax(np.diag(adjacent@C@adjacent.T))]
        D = np.diff(np.eye(m+1),axis=0)
        J = [(np.eye(m)-v[:,None])@D/x.sum() for x,v in zip(g,p)]
        jitter = leading(np.mean([j@j.T for j in J],axis=0))
        V = (leading(C),single/np.linalg.norm(single),jitter,alt/np.sqrt(2))
        rays = None if any(v is None for v in V) else np.array(V)
        models[key] = (avg,radius,rays)
        print('template',*key,len(part),len(set(d for d,_ in part)),rays is not None)
    return models


def assign(rows, models, rng=None):
    buckets = defaultdict(list)
    for day,(n,_),g in rows:
        x = np.asarray(g)/sum(g)
        buckets[n].append((day,x if rng is None else rng.permutation(x)))
    out = defaultdict(list)
    for n, group in buckets.items():
        keys = [k for k in models if k[0]==n]
        if not keys:
            if rng is None:
                print('no template',n,len(group))
            continue
        points = np.array([x for _,x in group])
        means = np.array([models[k][0] for k in keys])
        dist = np.linalg.norm(points[:,None,:]-means,axis=2)
        for (day,x),v in zip(group,dist):
            k = keys[v.argmin()]
            out[k].append((day,x,v.min()<=models[k][1]))
    return out


def scores(groups, models, omit=None, close=False, detail=False):
    results = {}
    for k,part in sorted(groups.items()):
        rows = [(d,x) for d,x,ok in part if (ok or not close) and d!=omit and d.year!=omit]
        days = len({d for d,_ in rows})
        V = models[k][2]
        if len(rows)<5 or days<2 or V is None:
            if detail:
                print('skip',*k,len(rows),days)
            continue
        Q = np.cov(np.array([x for _,x in rows]).T)
        if np.trace(Q) <= 1e-12:
            if detail:
                print('zero trace',*k)
            continue
        results[k] = (len(rows),days,np.diag(V@Q@V.T)/np.trace(Q))
    return results


def means(results):
    if not results:
        return np.full((2,4),np.nan)
    size, _, values = zip(*results.values())
    return np.array([np.mean(values,axis=0),np.average(values,axis=0,weights=size)])


def show(*args):
    *names,r = args
    print(*names,len(r),sum(v[0] for v in r.values()),fmt(means(r).flatten()))


def fmt(x):
    return ' '.join(f'{v:.8f}' for v in x)


def test(key,rows,models):
    sets = assign(rows,models)
    results = scores(sets,models,detail=True)
    for k,(n,days,fractions) in results.items():
        print('form',key,*k,n,days,fmt(fractions))
    show('primary',key,results)
    show('close',key,scores(sets,models,close=True))
    for k in results:
        show('drop',key,*k,{j:v for j,v in results.items() if j!=k})
    days = {d for d,_,_ in rows}
    for omit in sorted(days)+sorted({d.year for d in days}):
        show('omit',key,omit,scores(sets,models,omit=omit))
    a = means(results)
    delta = a[:,0]-a[:,1]
    rng = np.random.default_rng(1380)
    ge = valid = 0
    for _ in range(199):
        r = scores(assign(rows,models,rng),models)
        if len(r)>=3:
            valid += 1
            b = means(r)
            ge += int(np.all(b[:,0]-b[:,1]>=delta))
    print('shuffle',key,valid,ge)


if __name__=='__main__':
    a,b,c = map(Path,sys.argv[1:])
    rows = read(a,'S01',set())
    templates = fit(rows)
    seen = {g for _,_,g in rows}
    archives = []
    for key,path in [('S19',b),('S28V',c)]:
        held = read(path,key,seen)
        archives.append({g for _,_,g in held})
        test(key,held,templates)
    print('target matches',len(set.intersection(*archives)))
