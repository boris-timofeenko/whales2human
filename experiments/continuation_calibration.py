"""Hindsight ceiling and two prefix checks for continuation_time.py."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path
from runpy import run_path
import sys
from typing import NamedTuple

import numpy as np


api = run_path(str(Path(__file__).with_name('continuation_time.py')))
DEV,LATER,OTHER = [api[k] for k in ('DEV','LATER','OTHER')]
issue,waits,pace = [api[k] for k in ('issue','waits','pace')]
H,SEC = api['H'],api['SEC']


def ceiling(terms,verify):
    # terms has one row per distinct p in increasing order.
    terms = np.array([a for a in terms if a[1]>0])
    if not len(terms):
        return 0.,0.
    blocks = []
    for u,v in terms:
        a,b,n = u,v,1
        while blocks and blocks[-1][0]*b>blocks[-1][1]*a:
            x,y,k = blocks.pop()
            a,b,n = a+x,b+y,n+k
        blocks.append((a,b,n))
    pooled = np.array([a/b for a,b,n in blocks for _ in range(n)])
    if verify:
        for i,ratio in enumerate(pooled):
            # For each possible left end through i, take the smallest
            # block average for a right end >=i, then maximize over left.
            pool = []
            for j in range(i+1):
                u,v = terms[j:].cumsum(0)[i-j:].T
                pool.append(min(u/v))
            assert abs(max(pool)-ratio)<1e-10
    a,b = terms.T

    def gain(q):
        w = np.clip(q,0,1)
        return np.sum(2*w*a-w*w*b)

    return gain(pooled),gain(a/b)


class Trial(NamedTuple):
    tag: str
    typ: str
    earlier: bool
    now: bool
    key: int
    truth: tuple
    covariance: float
    norm: float
    risk: float
    upper: float
    event: tuple


def summarize(e):
    y = waits(e.target)[0]
    prior = waits(e.b)[0]
    z = pace(e.b,e.target)
    x = waits(e.a)[0]-z
    count = np.count_nonzero(y<H)
    favorable = []
    for j in range(count,4):
        v = y.copy()
        v[count:j] = y[count-1] if count else 0
        v[j:] = H
        favorable.append(x@(v-z)/3)
    return Trial(e.target.tag,e.b.typ,issue(e.b)[0]*5<=SEC,issue(e.target)[0]*5<=SEC,
                 api['bucket'](e),(int(e.b.typ==e.target.typ),int((y[0]<=.2)==(prior[0]<=.2))),
                 x@(y-z)/3,x@x/3,(y-z)@(y-z)/3,max(favorable),e)


class Prediction(NamedTuple):
    trial: Trial
    p: Fraction
    losses: np.ndarray
    support: int


def predict(test,training):
    types,binning = defaultdict(list),defaultdict(list)
    for r in training:
        types[r.typ].append(r)
        binning[r.typ,r.key].append(r)
    estimates = {}
    out = []
    for r in test:
        which = r.typ,r.key
        if which not in estimates:
            main = types[r.typ] or training
            subset = binning[which]
            p0 = [Fraction(1+sum(x.truth[j] for x in main),len(main)+2) for j in range(2)]
            p = [(sum(x.truth[j] for x in subset)+5*p0[j])/(len(subset)+5) for j in range(2)]
            estimates[which] = (p[0],np.array([p0,p],dtype=float),len({x.tag for x in types[r.typ]}))
        key,probs,support = estimates[which]
        out.append(Prediction(r,key,(probs-r.truth)**2,support))
    return out


def evaluate(rows,equal=True,verbose=False,verify=False):
    freq = Counter(r.trial.tag for r in rows)
    w = np.array([1/(len(freq)*freq[r.trial.tag]) if equal else 1/len(rows) for r in rows])
    losses = np.array([r.losses for r in rows])
    savings = (losses[:,0]-losses[:,1])*w[:,None]
    pkeys = sorted({r.p for r in rows})
    stats = {p:np.zeros(3) for p in pkeys}
    for r,v in zip(rows,w):
        t = r.trial
        stats[r.p] += v*np.array([t.covariance,t.norm,t.upper])
    a,b,upper = np.array(list(stats.values())).T
    risk = sum(r.trial.risk*v for r,v in zip(rows,w))
    best,free = ceiling(np.column_stack([a,b]),verify)
    optimistic,_ = ceiling(np.column_stack([upper,b]),verify)
    # Monotone nonnegative weights are sums of upper-tail indicators.
    tails = a[::-1].cumsum()[::-1]
    if tails.max()<=0:
        assert best<1e-12
    assert best<=free+1e-12 and optimistic>=best-1e-12
    label,tail = savings.sum(0)
    agreement = np.array([r.trial.earlier==r.trial.now for r in rows])
    support = np.array([r.support>=2 for r in rows])
    if verbose:
        print('upper tails',list(zip(map(str,pkeys),tails.tolist())))
        print('observed',len(rows),'unique p',len(pkeys),'risk',risk)
        print('best ordered, free, favorable (absolute)',best,free,optimistic)
        print('brier baseline, update',np.einsum('n,njk->jk',w,losses).flatten())
        for title,fn in [('day',lambda r:r.trial.tag),('prior',lambda r:r.trial.typ),
                         ('repeat',lambda r:r.trial.truth[0]),('agree',lambda r:r.trial.earlier==r.trial.now),
                         ('support',lambda r:r.support>=2)]:
            for z in sorted({fn(r) for r in rows}):
                keep = np.array([fn(r)==z for r in rows])
                print(title,z,keep.sum(),*savings[keep].sum(0))
    def restricted(select):
        if not select.any():
            return np.nan
        if not equal:
            return losses[select,0,0].mean()-losses[select,1,0].mean()
        counts = Counter(r.trial.tag for r,keep in zip(rows,select) if keep)
        return sum((r.losses[0,0]-r.losses[1,0])/counts[r.trial.tag] for r,k in zip(rows,select) if k)/len(counts)

    return np.array([best/risk,free/risk,optimistic,label,tail,
                     restricted(agreement),restricted(support),tails.max()])


def one_percent(rows):
    # Optimize MSE(P) - MSE(P + .07 p x) - .01 MSE(P) over missing
    # suffixes, holding the forecasts and date weights fixed.
    dates = defaultdict(list)
    for r in rows:
        t = r.trial
        event = t.event
        target,n = waits(event.target)
        z = pace(event.b,event.target)
        change = .07*float(r.p)*(waits(event.a)[0]-z)
        if n<3:
            # Completing the square gives an ordered projection task.
            lo = target[n-1] if n else 0
            center = (z+100*change)[n:]
            fit = [max(min(center[j:k].mean() for k in range(i+1,len(center)+1))
                       for j in range(i+1)) for i in range(len(center))]
            chosen = np.clip(fit,lo,H)
            assert np.all(np.diff(chosen)>=0)
            for k in range(len(center)+1):
                vertex = np.full_like(center,H)
                vertex[:k] = lo
                # Projection condition at every vertex implies it for
                # every convex combination, hence global optimality.
                assert (center-chosen)@(vertex-chosen)<=1e-12
            target[n:] = chosen
        residual = target-z
        adjusted = residual-change
        dates[t.tag].append((.99*(residual@residual)-adjusted@adjusted)/3)
    return np.mean([np.mean(v) for v in dates.values()])


def choices(panel):
    return list(product(*[(t,OTHER[t]) if t in OTHER else (t,) for t in panel]))


def main(root):
    _,groups,names = api['build'](root)
    bydate = {t:[summarize(e) for e in events] for t,events in groups.items()}
    dev,later = choices(DEV),choices(LATER)
    print('order: MSE fraction ordered / free, upper absolute, Brier gain for label / next gap / label within same opening class / label with support, max upper tail')
    summary = defaultdict(list)
    margins = defaultdict(list)
    for disjoint in [False,True]:
        for train in dev:
            train_label = dev.index(train)
            for test in [train]+later:
                panel = 'earlier' if test==train else 'later'
                view = train_label if panel=='earlier' else later.index(test)
                detailed = (train==dev[0] and test in (dev[0],later[0]) or
                            train==dev[-1] and test in (dev[-1],later[-1])) and not disjoint
                scored = []
                for t in test:
                    sel = [u for u in train if u[:3]!=t[:3] and
                           (not disjoint or names[u[:3]].isdisjoint(names[t[:3]]))]
                    scored.extend(predict(bydate[t],[r for d in sel for r in bydate[d]]))
                if detailed:
                    print('extreme',panel,train_label,view)
                full = evaluate(scored,verbose=detailed,verify=True)
                summary[panel,disjoint].append(full)
                if panel=="later":
                    margins[disjoint].append(one_percent(scored))
                print('combination',panel,disjoint,train_label,view,*full)
                if not disjoint:
                    pooled = evaluate(scored,equal=False)
                    summary[panel,'case weights'].append(pooled)
                    drops = np.array([evaluate([r for r in scored if r.trial.tag!=t])
                                      for t in sorted({r.trial.tag for r in scored})])
                    summary[panel,'omission'].extend(drops)
                    if detailed:
                        print('per-case',*pooled)
                        print('drop min',*drops.min(0))
                        print('drop max',*drops.max(0))
    for (panel,kind),m in summary.items():
        scores = np.array(m)
        print('summary',panel,kind,len(m))
        print('minimum',*scores.min(0))
        print('maximum',*scores.max(0))
        print('MSE clears 1% / absolute upper positive / Brier gain positive / upper tail positive',
              *np.sum(scores>[.01,.01,0,0,0,0,0,0],axis=0))

    for excluded,values in margins.items():
        assert len(values)==128
        print('later best margin over 1%, exclude wearers',excluded,
              'primary',values[0],'range',min(values),max(values),'passes',sum(m>=0 for m in values))


if __name__=='__main__':
    main(Path(sys.argv[1]))
