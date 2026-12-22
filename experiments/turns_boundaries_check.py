"""Check the frozen inputs after the hash-verified run. No imports from the scorer."""
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import pairwise
from math import exp, isfinite, log
from pathlib import Path
from runpy import run_path
from statistics import median, mean
import sys

HERE = Path(__file__).resolve().parent
old = run_path(str(HERE/'turns_motion_check.py'))
read = old['read']
load = run_path(str(HERE/'surface_chorus_check.py'))['load_sensor']


def rebuild(path):
    events, prev, gaps = {}, {}, {}
    streams,blocked = defaultdict(list),defaultdict(list)
    for i,r in enumerate(read(path),2):
        inc = [D(r.get(f'ICI{j}') or 0) for j in range(1,int(r['nClicks']))]
        key = (r['REC'][:6],r['REC'],r['Whale'])
        t = D(r['TsTo'])
        if min(inc,default=1)<=0 or abs(sum(inc)-D(r['Duration']))>D('.0001'):
            blocked[key].append((t,t+max(D(r["Duration"]),sum(abs(x) for x in inc))))
            continue
        for j,g in enumerate([0]+inc,1):
            t += g
            events[i,j] = (key[0],round(t*10**9))
            streams[key].append((t,(i,j)))
    for key,seq in streams.items():
        for (t,a),(u,b) in pairwise(sorted(seq)):
            if u-t>=D('.002') and all(t>right or u<left for left,right in blocked[key]):
                prev[b] = a
                gaps[b] = float((u-t)*1000)
    return events,prev,gaps


def links(one,two):
    buckets = defaultdict(list)
    for k,(tag,t) in two.items():
        buckets[tag,t//100000].append((k,t))
    hits = {}
    for k,(tag,t) in one.items():
        neighbors = [v for j in (-1,0,1) for v,u in buckets[tag,t//100000+j] if abs(u-t)<=100000]
        if len(neighbors)==1 and tag!='sw133a':
            hits[k] = neighbors[0]
    return hits


def valley(hist):
    pooled = Counter()
    for c in hist:
        for i,n in c.items():
            pooled[i] += n/c.total()
    y = [sum(exp(-((j-i)/9)**2/2)*v for i,v in pooled.items()) for j in range(462)]
    maxima = [j for j in range(1,461) if y[j]>max(y[j-1],y[j+1])]
    a,b = [max((j for j in maxima if lo<=exp(j/50)<=hi),key=y.__getitem__)
           for lo,hi in ((80,400),(800,8000))]
    return exp(min(range(a,b),key=y.__getitem__)/50)


def check(root, export):
    raw = read(root/'retagged.csv')
    days = {r['tag']:r['date'] for r in read(old['ROOT']/'deployments.csv')}
    freq = Counter(r['Tag'] for r in raw)
    primary = {}
    for tag in sorted(freq):
        if days[tag] not in primary or freq[tag]>freq[primary[days[tag]]]:
            primary[days[tag]] = tag
    take = set(primary.values())
    a,p,g = rebuild(root/'retagged.csv')
    b,q,h = rebuild(root/'sperm-whale-dialogues.csv')
    ab,ba = links(a,b),links(b,a)
    match = {k:v for k,v in ab.items() if ba.get(v)==k}
    assert (len(a),len(b),len(match))==(22152,21654,20609)
    assert [match[892,j] for j in range(1,20)]==[(902,j) for j in range(1,6)]+[
        (903,j) for j in range(1,15)]
    assert max(abs(a[k][1]-b[match[k]][1]) for k in match if k[0]==892)==2500
    assert g[892,6]==569.236 and not any(
        tag=='sw061b' and a[892,5][1]<t<a[892,6][1] for tag,t in a.values())
    assert median(g[892,j] for j in range(2,6)) / median(
        g[892,j] for j in range(7,20)) > 4.56
    shared = Counter((p[k][0]!=k[0],match[p[k]][0]!=match[k][0]) for k in p
                     if a[k][0] in take and k in match and p[k] in match
                     and q.get(match[k])==match[p[k]])
    assert shared=={(False,False):13333,(True,True):2616,(False,True):17}
    records = read(export)
    for edition,ev,prior,gaps,expected in [('S19A',a,p,g,(17422,2857,0,8)),
                                           ('S01',b,q,h,(16966,2772,0,31))]:
        dist = defaultdict(Counter)
        for k,gap in gaps.items():
            tag = ev[k][0]
            if tag in take and gap<=10000:
                dist[tag][round(50*log(gap))]+=1
        cuts = {t:valley([c for r,c in dist.items() if r!=t]) for t in dist}
        observed = Counter()
        seen = set()
        for r in records:
            if r['edition']!=edition:
                continue
            k = int(r['row']),int(r['position'])
            seen.add(k)
            tag = r['tag']
            assert ev[k]==(tag,int(r['time_ns']))
            assert (k in prior)==bool(r['gap_ms']), (k, prior.get(k), r)
            if tag in take and k in prior:
                assert abs(float(r['gap_ms'])-gaps[k])<.00001
                split = gaps[k]>=cuts[tag]
                assert abs(cuts[tag]-float(r['cut_ms']))<1e-8 and str(split)==r['split']
                observed[split,prior[k][0]!=k[0]]+=1
        assert seen==set(ev)
        assert (observed.total(),observed[1,1],observed[1,0],observed[0,1])==expected
        if edition=='S19A':
            train_hist = dist
    # Walk pointers from each possible break to check the tempo scan.
    nxt = {u:v for v,u in p.items()}
    for before,after,expected in [(3,3,(17,1,73,10)),(4,13,(2,1,18,2))]:
        n = [0]*4
        for k,ms in g.items():
            if a[k][0] not in take or not 300<=ms<=2000:
                continue
            left,right = [],[]
            u = v = k
            try:
                for _ in range(before):
                    u = p[u]
                    left.append(g[u])
                for _ in range(after):
                    v = nxt[v]
                    right.append(g[v])
            except KeyError:
                continue
            if max(left+right)<300:
                j = 2*int(ms>800)
                n[j]+=1
                if median(left)>=3*median(right):
                    n[j+1]+=1
                    if j==0:
                        assert k==(892,6)
        assert tuple(n)==expected
    bins = {}
    for k in sorted(match,key=lambda x:(a[x],x)):
        tag,t = a[k]
        if tag in take:
            bins.setdefault((tag,t//30000000000),k)
    assert len(bins)==436
    expected_depth = {892:4.54215,1650:.36137,2174:1.56670,2461:1.87586,1340:.57079,
                      1347:2.74387,1753:2.65374,293:-24.02806,1065:3.39972,1067:3.28726}
    data = {}
    for line in (HERE/'galapagos-ocean/extensions/tags.sha256').read_text().splitlines():
        digest,name = line.split()
        tag = 'sw'+name[5:9]
        if tag not in {t for t,i in bins} | {"sw090b"}:
            continue
        hz,depth,_,_ = load(root/name,digest,tag)
        def z(i):
            return median(depth[int(j*hz/10)] for j in range(i-4,i+1))
        for r in list(expected_depth):
            t,ns = a[r,int(raw[r-2]['nClicks'])]
            if t==tag:
                i = ns//100000000
                assert round(z(i+200)-z(i),5)==expected_depth.pop(r)
        for (t,_),k in bins.items():
            if t!=tag:
                continue
            i = a[k][1]//100000000
            start,end = int((i-204)*hz/10),int((i+200)*hz/10)
            if start>=1 and end<len(depth) and all(map(isfinite,depth[start:end+1])):
                data[k] = tag,[z(i),z(i)-z(i-50),z(i)-z(i-200)],z(i+200)-z(i)
    assert not expected_depth and len(data)==424
    tags = sorted({t for t,x,y in data.values()})
    assert len(tags)==13
    for j,wanted in enumerate([2.528455,2.535592,2.5350769,2.5344297]):
        errors = []
        for hold in tags:
            cut = valley([train_hist[t] for t in tags if t!=hold])
            train,test = [],[]
            for k,(t,x,y) in data.items():
                n,v = 1,k
                while v in p and g[v]<cut:
                    v = p[v]
                    n+=1
                col = [log(1+(k[1],match[k][1],n)[j-1])] if j else []
                (test if t==hold else train).append((t,x+col,y,k))
            preds = old['forecast'](train,test,len(test[0][1]))
            errors.append(mean(abs(v-r[2]) for v,r in zip(preds,test,strict=True)))
        assert abs(mean(errors)-wanted)<1e-7
    print('Both streams, valleys, shared edges, tempo, ten depth changes and all four daily mean errors verified.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    check(*map(Path,sys.argv[1:]))
