"""Exact repetition benchmark plus per-date donor sensitivity checks."""
from fractions import Fraction as F
from collections import Counter, defaultdict
from csv import DictReader
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import median
import sys


EARLY = '106a 114b 119b 061b 078a 085a 090b'.split()
LATE = '091b 097a 100b 115b 133b 134a 103a'.split()
ALT = {'106a':'106b','119b':'119a','078a':'078c','090b':'090a',
       '091b':'091a','100b':'100a','133b':'133a'}
PIN = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'


def extract(path):
    if not __debug__ or path.is_symlink() or path.stat().st_size>5000000:
        raise ValueError('Check flags and path')
    raw = path.read_bytes()
    if sha256(raw).hexdigest()!=PIN:
        raise ValueError('Check input')
    groups = defaultdict(list)
    for i,r in enumerate(DictReader(raw.decode().splitlines()),2):
        n = int(r['nClicks'])
        gaps = [F(r[f'ICI{j}']) for j in range(1,min(n,41))]
        t = F(r['TsTo'])
        groups[r['Tag'][2:],r['REC']].append(
            (t,i,t+sum(gaps),r['Whale'],r['guy_coda_type'],gaps,n))
    enroll = defaultdict(list)
    for (tag,_),seq in groups.items():
        past = []
        # The current row is appended to the history only after the decision.
        for r in sorted(seq):
            t,i = r[:2]
            own = [a for a in past if a[3]==r[3]]
            end = t-F(1,2)
            if own and 0<t-own[-1][0]<=15 and all(a[2]<=end for a in own):
                u = own[-1]
                choices = [a for a in past if a[0]>=u[0] and a[2]<=end
                           and a[3]!=u[3] and a[4]==u[4]]
                if choices:
                    h = max(choices,key=lambda a:(a[2],a[1]))
                    if h[6]!=u[6] or any(abs(g-k)>=F(1,500) for g,k in zip(h[5],u[5])):
                        enroll[tag].append((i,u[4],sum(u[5]),sum(r[5]),h[1],sum(h[5]),
                                            r[4]==u[4],h[6]==u[6]))
            past.append(r)
    return enroll


def views(tags):
    return list(product(*[(t,ALT[t]) if t in ALT else (t,) for t in tags]))


def stats(rows):
    terms = [((y-b)**2,(y-b)*(a-b),(a-b)**2) for _,_,b,y,_,a,*_ in rows]
    return tuple(sum(v)/len(rows) for v in zip(*terms)) if terms else None


def maximum(terms):
    total,cross,ss = map(sum,zip(*(t for t in terms if t)))
    best = min(F(1),max(F(),cross/ss)) if ss else F()
    return best,(2*best*cross-best**2*ss)/total


def ceiling(data):
    for tags in views(LATE):
        parts = {t:stats(data[t]) for t in tags}
        best,gain = maximum(parts.values())
        leave = []
        for t in tags:
            for i,*_ in data[t]:
                sub = stats([r for r in data[t] if r[0]!=i])
                _,v = maximum([p if k!=t else sub for k,p in parts.items()])
                leave.append((v,i))
        print('ceiling',tags[0],tags[2],tags[4],float(best),float(gain),
              'omit min/max',[(i,float(v)) for v,i in [min(leave),max(leave)]],
              '2774',[float(v) for v,i in leave if i==2774])


def panel(data,train,tests,earlier):
    pools = defaultdict(list)
    for t in train:
        for i,k,b,y,j,a,repeat,equal in data[t]:
            pools[k].append((t,j,a))
    cache = {}
    trial = defaultdict(list)
    for t in sorted(set().union(*tests)):
        for i,k,b,y,_,a,repeat,equal in data[t]:
            if (t,k) not in cache:
                refs = [(tag,j,x) for tag,j,x in pools[k] if tag!=t]
                unique = dict((j,x) for tag,j,x in refs)
                center = median(x for tag,j,x in refs) if refs else None
                cache[t,k] = len({tag for tag,j,x in refs}),list(unique.values()),center
            count,peers,center = cache[t,k]
            if not peers:
                peers,center = [b],b
            # Loss coefficients for squared and absolute error under the specified 7% step.
            def err(val):
                return abs(y-b-F(7,100)*(val-b))
            if list(train)==EARLY and i==3172:
                # Downweighting may make the nearer target the worse prediction.
                assert len(peers)==7 and count==1 and repeat
                assert all(abs(a-y)<abs(x-y) and err(a)>err(x) for x in peers)
                assert max(peers)<a<y<b
                roots = [2*(b-y)/(2*b-a-x) for x in peers]
                print('3172 breakpoints',float(min(roots)),float(max(roots)))
                print('3172',len(peers),'better target but worse small update',
                      float(abs(y-a)),float(min(abs(y-x) for x in peers)),
                      float(err(a)),float(max(map(err,peers))))
            metrics = []
            for p in (2,1):
                mix = sum(err(v)**p for v in peers)/len(peers)
                metrics.extend((err(a)**p,err(b)**p,err(center)**p,mix))
            trial[t].append((i,count,repeat,equal,tuple(metrics)))
    # Average within date first. The exact fractions are small enough here.
    agg = {}
    for cut in (0,1,2):
        for repeat in (False,True):
            for t,rows in trial.items():
                for drop in (False,True):
                    use = [z for i,n,r,e,z in rows if n>=cut and (r or not repeat)
                           and (not drop or i!=3172)]
                    if use:
                        agg[cut,repeat,t,drop] = (len(use),tuple(sum(x)/len(use) for x in zip(*use)))
    if list(train)==EARLY or list(train)==[ALT.get(t,t) for t in EARLY]:
        tags = (EARLY if earlier else LATE)
        if list(train)!=EARLY:
            tags = [ALT.get(t,t) for t in tags]
        odd = [[z for i,n,r,e,z in trial[t] if not e] for t in tags]
        means = [tuple(sum(x)/len(x) for x in zip(*rows)) for rows in odd if rows]
        totals = [sum(v) for v in zip(*means)]
        print('unequal at issue',tags[0],sum(map(len,odd)),len(means),
              [float(1-totals[j]/totals[j+3]) for j in (0,4)] if totals else [])
    for tags in tests:
        for cut in (0,1,2):
            for repeat in (False,True):
                for drop in (False,True):
                    by = [agg[cut,repeat,t,drop] for t in tags if (cut,repeat,t,drop) in agg]
                    if len(by)<5:
                        continue
                    totals = [sum(v) for v in zip(*(x for n,x in by))]
                    margins = [[row[j+3]-row[j] for n,row in by] for j in (0,4)]
                    wins = [sum(v)>0 for v in margins]
                    robust = all(sum(v)>max(v) for v in margins)
                    if list(tags)==(EARLY if earlier else LATE) and list(train)==EARLY and not drop:
                        gains = [[float(1-totals[j]/totals[j+k]) for k in (1,2,3)] for j in (0,4)]
                        print('gains',earlier,cut,repeat,len(by),sum(n for n,v in by),gains)
                    yield (cut,repeat,drop),(*wins,all(wins),robust)
        if not earlier:
            own = [[row for row in data[t] if row[7] and cache[t,row[1]][0]]
                   for t in tags if t!='103a']
            best,gain = maximum([stats(rows) for rows in own])
            yield 'equal omit 103a',(gain>0,gain>F(1,100))
    if not earlier and list(train)==EARLY:
        print('4R2 donors by date',Counter(dict((j,t) for t,j,a in pools['4R2']).values()))
        print('103a support',[(i,n,r) for i,n,r,e,z in trial['103a']])


def main(root):
    data = extract(root/'S19A/retagged.csv')
    assert [sum(len(data[t]) for t in tags) for tags in (EARLY,LATE)]==[490,110]
    ceiling(data)
    for earlier in (True,False):
        results = defaultdict(list)
        for train in views(EARLY):
            for label,flags in panel(data,train,[train] if earlier else views(LATE),earlier):
                results[label].append(flags)
        for label,bits in results.items():
            print('ahead',earlier,label,len(bits),list(map(sum,zip(*bits))))


if __name__=='__main__':
    main(Path(sys.argv[1]))
