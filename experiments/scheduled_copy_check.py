"""Audit local --rows output. Rebuild accepted marks, then check reported gains."""
from bisect import bisect_right
from collections import defaultdict
from csv import DictReader
from fractions import Fraction as F
from hashlib import sha256
from math import floor, fsum, log
from pathlib import Path
import sys


EARLY = '106a 114b 119a 061b 078a 085a 090a'.split()
LATE = '091a 097a 100b 103a 115b 134a'.split()
TICKS = [306250,233600,334400,268000,355700,342300,397958,
         403041,265737,382230,446952,94948,261749]


def read(path,digest):
    assert __debug__ and not path.is_symlink() and path.stat().st_size<64_000_000
    raw = path.read_bytes()
    if sha256(raw).hexdigest()!=digest:
        raise ValueError('Check release')
    return DictReader(raw.decode().splitlines())


def reconstruct(root):
    # Work in tenths of a second. At each decision truncate the mark lists.
    cross = defaultdict(set)
    for r in read(root/'S01/sperm-whale-dialogues.csv',
                  '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'):
        cross[r['REC'][2:6],F(r['TsTo'])].add(r['REC'])
    calls,marks = defaultdict(list),defaultdict(list)
    source = read(root/'S19A/retagged.csv',
                  '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    for i,r in enumerate(source,2):
        tag = r['Tag'][2:]
        if tag not in EARLY+LATE:
            continue
        t,rec = F(r['TsTo']),r['REC']
        if rec=='sw061b00':
            rec, = cross[tag,t]
        u = 10*t
        calls[tag].append((u,i,(rec,int(r['Whale']))))
        marks[tag].append((u,i))
        for j in range(1,41):
            gap = F(r[f'ICI{j}'] or 0)
            if gap<=0:
                break
            u += 10*gap
            marks[tag].append((u,i))

    for tag,end in zip(EARLY+LATE,TICKS,strict=True):
        seq = sorted(calls[tag])
        events = sorted(marks[tag])
        clocks = [m[0] for m in events]
        limit = 0

        def visible(c):
            return events[:bisect_right(clocks,c+4)]

        for t,i,key in seq:
            if key[1]==1 or t<limit:
                continue
            prefix = [(s,r,k) for s,r,k in seq if s<=t+4]
            prior = [(s,r) for s,r,k in prefix if k==key and s<t]
            if not prior:
                continue
            a,j = prior[-1]
            if not 30<=t-a<=100 or sum(s in (t,a) for s,_,_ in prefix)!=2:
                continue
            d = floor(t-a+F(1,2))
            if t-d<185 or t+114>=end:
                continue
            seen = visible(t)
            if any(r!=i and s>=t-15 for s,r in seen):
                continue
            limit = t+128
            left = min([s-a for s,r in seen if r==j and s>a]+[4])
            right = min([s-t for s,r in seen if r==i and s>t]+[4])
            x = int(left-right>=F('0.1'))-int(right-left>=F('0.1'))
            for h in range(d,101,5):
                free = visible(t+h)[-1][0]<t+h-15
                if free:
                    break
            yield tag,j,i,d,h,x,int(free)


def check(panel,rows):
    # Recompute risk changes directly. For shrinkage evaluate all stationary points.
    def mean(fn):
        out = []
        for tag in panel:
            v = [fn(x,y,f) for t,x,y,f in rows if t==tag]
            out.append(fsum(v)/len(v))
        return fsum(out)/len(out)

    step = log(1.10)
    b = mean(lambda x,y,f:x*x)
    a,u = [],[]
    for i in range(5):
        a.append(mean(lambda x,y,f:x*y[i]))
        u.append(mean(lambda x,y,f:-x*f[i]))
        gain = mean(lambda x,y,f:(y[i]-f[i])**2-(y[i]-f[i]-step*x)**2)
        assert abs(gain-(2*step*(a[i]+u[i])-step**2*b))<1e-12
        print('direct',panel[0],i,'%.10f'%gain)
    l0 = mean(lambda x,y,f:y[0]**2)
    l1 = mean(lambda x,y,f:-2*y[0]*f[0])
    l2 = mean(lambda x,y,f:f[0]**2)
    assert l2>0 and 4*l0*l2>l1*l1 and b>0
    p,q = a[0],u[0]
    candidates = [0.,1.]
    if q*l1!=2*p*l2:
        stationary = (p*l1-2*q*l0)/(q*l1-2*p*l2)
        if 0<stationary<1:
            candidates.append(stationary)
    for w in candidates:
        best = max(p+q*w,0)**2/(b*(l0+l1*w+l2*w*w))
        print('weight %.10f ceiling %.9f%%'%(w,100*best))
    lo,hi = 0.,1.
    for i in (1,2,3,4,5):
        offset,slope = (v[0]-v[i] if i<5 else v[0]-v[2]-v[3]+v[4] for v in (a,u))
        print('contrast',i,'%.10f %.10f'%(offset,slope))
        if slope>0:
            lo = max(lo,-offset/slope)
        elif slope<0:
            hi = min(hi,-offset/slope)
        elif offset<=0:
            hi = -1
    print('timing interval endpoints',lo,hi,'(roots excluded, empty if reversed)')


def gap_bounds(panel,records,source):
    # After-score check of the update alone. Freeze times and predictions.
    residuals = []
    step = log(1.10)
    flexible = 0
    for (tag,j,i,_,_,_,_),(_,x,y,f) in records:
        if tag not in panel:
            continue
        a,b = source[j],source[i]
        assert min(a,b)>F('.002')
        choices = set()
        for delta in [F('-.002'),F(0),F('.002')]:
            diff = min(F('.4'),a+delta)-min(F('.4'),b-delta)
            val = int(diff>=F('.01'))-int(diff<=F('-.01'))
            if not delta:
                assert val==x
            choices.add(val)
        assert max(choices)-min(choices)<=1
        flexible += int(len(choices)>1)
        r = [m-n for m,n in zip(y,f)]
        gains = [(2*step*z*r[0]-(step*z)**2,2*step*z*(r[0]-r[2]),
                  2*step*z*(r[0]-r[2]-r[3]+r[4])) for z in choices]
        residuals.append((tag,r[0]**2,*[fn(v) for v in zip(*gains) for fn in (min,max)]))
    means = []
    for t in panel:
        group = [v for k,*v in residuals if k==t]
        means.append([fsum(col)/len(group) for col in zip(*group)])
    risk,*limits = [fsum(col)/len(panel) for col in zip(*means)]
    print('flexible',flexible,'B %',*[100*v/risk for v in limits[:2]])
    print('B-P then B-P-R+S',*limits[2:])


if __name__=='__main__':
    roster,rows = [],[]
    for line in Path(sys.argv[2]).read_text().splitlines():
        if line.startswith('row '):
            _,tag,j,i,d,h,x,free,_,_,*vals = line.split()
            roster.append((tag,int(j),int(i),F(d)*10,F(h)*10,int(x),int(free)))
            z = list(map(float,vals))
            assert len(z)==10
            rows.append((tag,int(x),z[:5],z[5:]))
    if not __debug__ or len(rows)!=304 or roster!=list(reconstruct(Path(sys.argv[1]))):
        raise ValueError('Check roster')
    print('prefix roster matches',len(rows))
    src = read(Path(sys.argv[1])/'S19A/retagged.csv',
               '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    selected = {i for _,a,b,*_ in roster for i in [a,b]}
    assert len(selected)==2*len(roster)
    gaps = {i:F(r['ICI1']) for i,r in enumerate(src,2) if i in selected}
    for panel in [EARLY,LATE]:
        check(panel,rows)
        gap_bounds(panel,zip(roster,rows),gaps)
