"""Two binary controls for the continuation forecast. No new data."""
from collections import defaultdict
from pathlib import Path
from runpy import run_path
import sys
from typing import NamedTuple

import numpy as np


cal = run_path(str(Path(__file__).with_name('continuation_calibration.py')))
api = cal['api']


def fast(c):
    return int(5*api['issue'](c)[0]<=api['SEC'])


def quick(c):
    return int(api['waits'](c)[0][0]<=.2)


class Record(NamedTuple):
    i: int
    truth: int
    typ: str
    m: int
    ratio: int
    cue: tuple
    other_agrees: int

    def keys(self):
        return [(self.typ,self.ratio), (self.typ,self.m),
                (self.typ,self.m,self.ratio), (self.typ,self.m,self.ratio,self.cue)]


def collect(e,j):
    prior = quick(e.b)
    a = quick(e.a)
    m = int(fast(e.target)==(prior if j else fast(e.b)))
    truth = int(quick(e.target)==prior if j else e.target.typ==e.b.typ)
    return Record(e.target.i,truth,e.b.typ,m,api['bucket'](e),(fast(e.a),a),int(a==prior))


def forecast(training,test):
    tables = [defaultdict(list) for _ in range(4)]
    types = defaultdict(list)
    for r in training:
        types[r.typ].append(r.truth)
        for t,k in zip(tables,r.keys()):
            t[k].append(r.truth)
    subset = [r.truth for r in training]
    out = []
    skipped = np.zeros(5,dtype=int)
    for r in test:
        source = types[r.typ] or subset
        skipped[0] += not types[r.typ]
        p0 = (1+sum(source))/(2+len(source))
        values = [1.,r.m,p0]
        for j,(t,k) in enumerate(zip(tables,r.keys())):
            y = t[k]
            parent = p0 if j<2 else values[-1]
            values.append((sum(y)+5*parent)/(len(y)+5))
            skipped[j+1] += not y
        z = values[5]
        forecasts = values+[z+.07*(r.other_agrees-z)]
        out.append([(x-r.truth)**2 for x in forecasts]+[
            (r.truth-z)*(r.other_agrees-z), (r.other_agrees-z)**2])
    return np.array(out),skipped


def compare(mean,wait):
    yes,m,p0,p,c,b,a,fixed,num,den = mean
    gains = [p0-c,c-p,c-b,b-a]
    if wait:
        w = np.clip(num/den,0.,1.) if den else 0.
        gains.extend([b-fixed,2*w*num-w*w*den,w])
        assert gains[-2]+1e-12>=max(gains[-3],0)
    return gains


def selftest():
    test = Record(99,0,'t',1,0,(0,1),1)
    train = [test._replace(truth=1,ratio=1),test._replace(m=0),test._replace(cue=(1,1))]
    a,miss = forecast(train,[test])
    assert np.array_equal(miss,[0,0,0,0,1])
    c = (1+5*.4)/7
    b = 5*c/6
    assert np.allclose(a[0,:8]**.5,[1,1,.4,2/7,c,b,b,b+.07*(1-b)])
    a,miss = forecast(train,[test._replace(typ='z')])
    assert miss.all() and np.allclose(a[0,2:7],.4**2)


def replacement(training,test,ref_cases,test_cases):
    # The same training cells and shrinkage as forecast(). For the last
    # level reuse the actual trained table under each changed cue.
    cells = [defaultdict(list) for _ in range(3)]
    types = defaultdict(list)
    bank = defaultdict(dict)
    for e,r in zip(ref_cases,training,strict=True):
        types[r.typ].append(r.truth)
        bank[r.typ][e.a.i] = r.cue
        for t,k in zip(cells,r.keys()[1:]):
            t[k].append(r.truth)
    subset = [r.truth for r in training]
    out,local = [],[]

    def update(y,p):
        return (sum(y)+5*p)/(len(y)+5)

    for e,r in zip(test_cases,test,strict=True):
        source = types[r.typ] or subset
        p0 = (1+sum(source))/(2+len(source))
        kc,kb,ka = r.keys()[1:]
        c = update(cells[0][kc],p0)
        b = update(cells[1][kb],c)
        a = update(cells[2][ka],b)
        twin_c = update(cells[0][kc],c)
        twin_b = update(cells[1][kb],b)

        def predict(cue):
            return update(cells[2][kb+(cue,)],b)

        def loss(v):
            return (v-r.truth)**2

        values = {cue:predict(cue) for cue in set(bank[r.typ].values())}
        donors = np.array([values[k] for k in bank[r.typ].values()] or [b])
        out.append([loss(b),loss(a),loss(c)-loss(twin_c),loss(twin_c)-loss(b),
                    loss(b)-loss(twin_b),loss(twin_b)-loss(a),
                    loss(donors).mean()-loss(a),loss(donors.mean())-loss(a),
                    np.any(abs(donors-a)>1e-12)])
        if e.older:
            alt = predict((fast(e.older),quick(e.older)))
            local.append([loss(alt)-loss(a),abs(alt-a)>1e-12])
    return np.array(out),np.array(local).reshape(-1,2)


def diagnostics(groups):
    print('replacement: twin C over C, B over twin C, twin B over B, A over twin B, '
          'A over donor, A over donor mean, A over local, changed donor n, local n, changed local n, local dates')
    dev = cal['choices'](api['DEV'])
    later = cal['choices'](api['LATER'])
    for j in (0,1):
        print('diagnostic target',('label','wait')[j])
        byday = {t:[collect(e,j) for e in es] for t,es in groups.items()}
        runs = defaultdict(list)
        for i,train in enumerate(dev):
            for test in [train]+later:
                panel = 'earlier' if train==test else 'later'
                full,local = [],[]
                for t in test:
                    if not byday[t]:
                        continue
                    ref = [d for d in train if d[:3]!=t[:3]]
                    events = [e for d in ref for e in groups[d]]
                    training = [r for d in ref for r in byday[d]]
                    f,h = replacement(training,byday[t],events,groups[t])
                    initial,_ = forecast(training,byday[t])
                    assert np.max(abs(initial[:,5:7]-f[:,:2]))<1e-12
                    full.append(f)
                    if len(h):
                        local.append(h)
                scores = np.mean([v.mean(0) for v in full],axis=0)[2:-1]
                extra = np.mean([v[:,0].mean() for v in local]) if local else np.nan
                runs[panel].append([*scores,extra,sum(v[:,-1].sum() for v in full),
                                    sum(len(v) for v in local),sum(v[:,1].sum() for v in local),len(local)])
                if (train==dev[0] and test in (dev[0],later[0])) or (train==dev[-1] and test in (dev[-1],later[-1])):
                    print('choice',panel,i,api['fmt'](runs[panel][-1]))
        for panel,values in runs.items():
            m = np.array(values)
            print('diagnostic',panel,len(m))
            print('range low',api['fmt'](m.min(0)))
            print('range high',api['fmt'](m.max(0)))
            print('gain counts',*(m[:,:7]>1e-12).sum(0))


def main(root):
    selftest()
    _,groups,names = api['build'](root)
    dev = cal['choices'](api['DEV'])
    later = cal['choices'](api['LATER'])
    for j in (0,1):
        print('target',('label','wait')[j])
        print('losses yes, M, p0, p, C, B, A, [fixed]')
        print('gains C over p0, p over C, B over C, A over B, [fixed and best over B, best weight]')
        byday = {t:[collect(e,j) for e in es] for t,es in groups.items()}
        runs = defaultdict(list)
        for exclude in [False,True]:
            for i,train in enumerate(dev):
                for test in [train]+later:
                    panel = 'earlier' if train==test else 'later'
                    detailed = not exclude and ((train==dev[0] and test in (dev[0],later[0]))
                                                or (train==dev[-1] and test in (dev[-1],later[-1])))
                    if detailed:
                        print('study',panel,i)
                    missing = np.zeros(5,dtype=int)
                    series = []
                    for t in test:
                        if not byday[t]:
                            continue
                        ref = [r for d in train if d[:3]!=t[:3] and
                               (not exclude or names[d[:3]].isdisjoint(names[t[:3]])) for r in byday[d]]
                        risk,counts = forecast(ref,byday[t])
                        series.append(risk)
                        missing += counts
                        if detailed:
                            print('day',t,len(risk),sum(r.truth for r in byday[t]),api['fmt'](compare(risk.mean(0),j)))
                            if panel=='later' and i==0:
                                for r,v in zip(byday[t],risk):
                                    if r.m!=r.truth:
                                        print('M missed',r.i,r.m,r.truth,api['fmt'](v[4:7]))
                    daily = np.array([v.mean(0) for v in series])
                    main_risk = daily.mean(0)
                    gains = compare(main_risk,j)
                    if detailed:
                        print('losses',api['fmt'](main_risk[:7+j]))
                        print('unsupported p0 p C B A',*missing)
                        print('gains',api['fmt'](gains))
                    runs[panel,'exclude' if exclude else 'main'].append(gains)
                    if not exclude:
                        runs[panel,'pooled'].append(compare(np.concatenate(series).mean(0),j))
                        for v in daily:
                            runs[panel,'omit'].append(compare((daily.sum(0)-v)/(len(daily)-1),j))
        for (panel,kind),rows in runs.items():
            a = np.array(rows)
            print('summary',panel,kind,len(a))
            print('min',api['fmt'](a.min(0)))
            print('max',api['fmt'](a.max(0)))
            print('positive',*(a>1e-12).sum(0))

    diagnostics(groups)


if __name__=='__main__':
    main(Path(sys.argv[1]))
