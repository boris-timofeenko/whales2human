"""T-1386. Decimal reconstruction and SVD, using the fixed workbook columns."""
import csv
import hashlib
import re
import sys
import zipfile
from collections import defaultdict
from datetime import date
from decimal import Decimal
from pathlib import Path
import numpy as np

PINS = ('53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45',
        '9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4',
        '0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8')


def records(i,path):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=PINS[i]:
        raise ValueError('Unrecognized input')
    if i==2:
        # Only numeric cells G,H,I,M,O:W of the pinned FULL worksheet.
        with zipfile.ZipFile(path) as z:
            xml = z.read('xl/worksheets/sheet2.xml').decode('utf-8')
        for row in xml.split('</row>')[1:]:
            v = dict(re.findall(r'<c r="([GHIMO-W])[0-9]+"[^>]*><v>([-.0-9Ee+]+)</v>',row))
            if v.get('G') in ('2019','2020'):
                d = date(*(int(v[j]) for j in 'GHI'))
                yield d, int(v.get('M',0)), '', [v.get(j,'0') for j in 'OPQRSTUVW']
    else:
        with path.open(encoding='utf-8-sig') as f:
            reader = csv.reader(f)
            next(reader)
            for r in reader:
                if i==0:
                    if int(r[0])>4930 or 'NOISE' in r[13]:
                        continue
                    if {r[13],r[15]} & {'','NA','#N/A','UNK','unclassified'}:
                        continue
                    yield date(*map(int,r[1].split('/')[::-1])),int(r[2]),r[13],r[4:13]
                elif r[4]=='CAR' and int(r[2])<=1995:
                    m,d,y = map(int,r[3].split('/'))
                    yield date(y,m,d),int(r[5]),'',r[7:16]


def parse(i,prior):
    seen = defaultdict(list)
    for d,n,t,values in records(i,Path(sys.argv[i+1])):
        if not 5<=n<=10:
            continue
        g = tuple(round(Decimal(s or '0')*10**9) for s in values[:n-1])
        if min(g)<1 or g in prior:
            continue
        if any(max(map(abs,(a-b for a,b in zip(g,h)))) < 2000000 for h in seen[n,d]):
            continue
        seen[n,d].append(g)
        yield d,(n,t),g


def ray(x):
    _,s,w = np.linalg.svd(x,full_matrices=False)
    if s[0]**2-s[1]**2<=1e-12:
        return None
    return w[0]


def unit(x):
    return x/np.linalg.norm(x)


train = defaultdict(list)
prior = set()
for d,k,g in parse(0,set()):
    prior.add(g)
    train[k].append((d,g))
templates = {}
axes = {}
for k in sorted(train):
    rows = train[k]
    if len(rows)<10 or len(set(d for d,g in rows))<2:
        continue
    g = np.array([v for d,v in rows],dtype=float)
    p = np.array([x/x.sum() for x in g])
    mu = p.mean(0)
    templates[k] = mu
    x = (p-mu)/np.sqrt(len(p)-1)
    top = ray(x)
    z = np.zeros(k[0]-1)
    z[np.argmax((x*x).sum(0))] = 1
    single = unit(z-z.mean())
    e = np.eye(k[0]-1)
    j = np.argmax(np.sum(np.diff(x,axis=1)**2,axis=0))
    pair = unit(e[j]-e[j+1])
    changes = []
    for y,raw in zip(p,g):
        # Vary first, internal and last timestamps one at a time.
        changes.extend(np.vstack([y-e[0],-np.diff(e,axis=0),e[-1]-y])*(1e9/raw.sum()))
    jitter = ray(np.array(changes)/np.sqrt(len(g)))
    if top is not None and jitter is not None:
        axes[k] = (top,single,jitter,pair)


def numbers(values):
    return ' '.join(f'{v:.8f}' for v in values)


for i,key in enumerate(('S19','S28V'),1):
    groups = defaultdict(list)
    for d,(n,_),g in parse(i,prior):
        p = np.array(g)/sum(g)
        match = [(np.dot(p-m,p-m),k) for k,m in templates.items() if k[0]==n]
        if match:
            groups[min(match)[1]].append((d,p))
    tally = []
    for k,values in sorted(groups.items()):
        days = len(set(d for d,p in values))
        if len(values)<5 or days<2 or k not in axes:
            continue
        p = np.array([x for d,x in values])
        deviations = p-p.mean(0)
        energy = np.sum(deviations**2)
        if energy <= 1e-12*(len(values)-1):
            continue
        scores = [np.sum((deviations@v)**2)/energy for v in axes[k]]
        print('form',key,*k,len(values),days,numbers(scores))
        tally.append((scores,len(values)))
    a,b = zip(*tally)
    print('primary',key,len(b),sum(b),numbers(np.mean(a,0)),numbers(np.average(a,0,weights=b)))
