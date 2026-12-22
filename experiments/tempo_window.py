"""Audit what an overlap condition selects. No role identification from audio."""
from collections import Counter, defaultdict
from csv import DictReader
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np


DEV = '106a 114b 119b 061b 078a 085a 090b'.split()
LATE = '091b 097a 100b 115b 133b 134a 103a'.split()
OTHER = dict(zip('106a 119b 078a 090b 091b 100b 133b'.split(),
                 '106b 119a 078c 090a 091a 100a 133a'.split()))
S19 = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
S01 = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
SEC = 10**18


def read(path,key):
    if not __debug__ or path.is_symlink() or path.stat().st_size>5000000:
        raise ValueError('Check input or flags')
    raw = path.read_bytes()
    if sha256(raw).hexdigest()!=key:
        raise ValueError('Unexpected table')
    return DictReader(raw.decode().splitlines())


def tick(v):
    x = Decimal(v)*SEC
    assert x==int(x)
    return int(x)


@dataclass(frozen=True)
class Call:
    line: int
    start: int
    role: str
    kind: str
    count: int
    gaps: tuple

    @property
    def d(self):
        return sum(self.gaps)

    @property
    def end(self):
        return self.start+self.d

    def suspect(self):
        return self.count!=len(self.gaps)+1 or min(self.gaps,default=0)<=0

    def same(self,x):
        return self.count==x.count and all(abs(i-j)<SEC//500 for i,j in zip(self.gaps,x.gaps))


def dataset(root,repair):
    names = defaultdict(list)
    for x in read(root/'S01/sperm-whale-dialogues.csv',S01):
        if x['REC'].startswith('sw061b'):
            names[tick(x['TsTo'])].append(x['REC'])
    groups = defaultdict(list)
    assigned = Counter()
    for i,x in enumerate(read(root/'S19A/retagged.csv',S19),2):
        n = int(x['nClicks'])
        c = Call(i,tick(x['TsTo']),x['Whale'],x['guy_coda_type'],n,
                 tuple(tick(x['ICI'+str(j)]) for j in range(1,min(n,41))))
        assert c.kind and 'noise' not in c.kind.lower()
        tag,rec = x['Tag'][2:],x['REC']
        if repair and rec=='sw061b00':
            assert tag=='061b'
            rec, = set(names[c.start])
            assigned[rec] += 1
        groups[tag,rec].append(c)
    if repair:
        print('restored',assigned)
    print('suspect',sum(c.suspect() for g in groups.values() for c in g))
    return groups


@dataclass(frozen=True)
class Trial:
    tag: str
    u: Call
    v: Call
    p: Call
    f: Call | None
    prior: tuple
    ready: bool

    def window(self,rule):
        if rule=='start':
            return self.ready
        if self.u.kind!=self.v.kind:
            return False
        if rule=='repeat':
            return True
        if not self.f or self.f.same(self.v):
            return False
        lag = self.f.start-self.v.start
        if rule=='original':
            return lag<self.v.d
        scale,n = rule
        return 4*lag<n*(self.u.d if scale=='old' else SEC)

    def inputs(self):
        m = (self.u.d-sum(c.d for c in self.prior)/len(self.prior))/SEC if self.prior else 0
        return [1,m,self.u.d/SEC,(self.p.d-self.u.d)/SEC,
                (self.f.d-self.u.d)/SEC if self.f else float('nan')]


def candidates(groups):
    by_tag = defaultdict(list)
    for (tag,rec),group in groups.items():
        prev = defaultdict(list)
        for v in sorted(group,key=lambda x:(x.start,x.line)):
            own = prev[v.role]
            own.append(v)
            if len(own)==1:
                continue
            u = own[-2]
            if not 0<v.start-u.start<=15*SEC:
                continue
            recent = tuple(a for a in own[:-2] if a.kind==u.kind and u.start-a.start<=60*SEC)[-3:]
            p = max((x for x in group if x.role!=u.role and x.kind==u.kind
                     and x.start>=u.start and x.end<=v.start-SEC//2),
                    key=lambda x:(x.end,x.line),default=None)
            if p is None or u.same(p):
                continue
            f = min((x for x in group if x.role==p.role and x.kind==u.kind and x.start>=v.start),
                    key=lambda x:(x.start,x.line),default=None)
            by_tag[tag].append(Trial(tag,u,v,p,f,recent,
                                      all(c.end<=v.start-SEC//2 for c in own[:-1])))
    return by_tag


def matrices(train,test,n):
    means = defaultdict(list)
    for r in train:
        means[r.u.kind].append(r.u.d)
    means = {k:sum(v)/len(v)/SEC for k,v in means.items()}
    def xy(rows):
        matrix = np.array([r.inputs()[:n] for r in rows])
        matrix[:,2] -= [means.get(r.u.kind,r.u.d/SEC) for r in rows]
        return matrix,np.array([(r.v.d-r.u.d)/SEC for r in rows])
    return xy(train),xy(test)


def fit(x,y):
    beta,_,rank,_ = np.linalg.lstsq(x,y,rcond=None)
    if rank!=x.shape[1]:
        raise ArithmeticError('singular fit')
    return beta


def delta(rows):
    if len(rows)<15:
        return None
    (x,y),_ = matrices(rows,rows,5)
    try:
        beta = fit(x,y)
    except ArithmeticError:
        return None
    return float(beta[3]-beta[4])


def predictive(train,test,ctrl):
    folds = []
    for tag in sorted({z.tag for z in test}):
        rows = [z for z in test if z.tag==tag]
        known = [z for z in train if z.tag!=tag]
        (x,y),(a,b) = matrices(known,rows,5 if ctrl else 4)
        errs = [b]
        for col in ([0,1,2],[0,1,2,3])+(([0,1,2,4],) if ctrl else ()):
            errs.append(b-a[:,col]@fit(x[:,col],y))
        folds.append((tag,rows,np.stack(errs,axis=1)))
    return folds


def sample(bank,tags,rule):
    return [r for tag in tags for r in bank[tag] if r.window(rule)]


def score(train,test,ctrl,verbose):
    fs = predictive(train,test,ctrl)
    if not fs:
        return
    for power in (2,1):
        loss = [abs(e)**power for _,_,e in fs]
        means = np.array([a.mean(axis=0) for a in loss])
        avg = means.mean(axis=0)
        print('MSE' if power==2 else 'MAE',len(fs),avg.round(9).tolist(),
              'gain vs history, repeat',np.round(1-avg[2]/avg[[1,0]],8).tolist())
        if not verbose:
            continue
        omitted = []
        removed = []
        for (tag,rows,_),ll,m in zip(fs,loss,means):
            other = means.sum(axis=0)-m
            if len(fs)>1:
                omitted.append((1-other[2]/other[1],tag))
            if len(ll)>1:
                er = other+(ll.sum(axis=0)-ll)/(len(ll)-1)
                removed.extend((1-v[2]/v[1],r.v.line) for v,r in zip(er,rows))
            elif len(fs)>1:
                removed.append((1-other[2]/other[1],rows[0].v.line))
            if power==2:
                print(tag,len(rows),m.round(8).tolist())
        if omitted:
            print('omit date',min(omitted),max(omitted),'omit test',min(removed),max(removed))


def footprint(rows):
    for sub in (rows,[r for r in rows if r.v.role=='1']):
        for ms in (0,10,50):
            for rank in (0,1,-1):
                counts = Counter()
                for r in sub:
                    if rank==1 and not r.f.gaps:
                        continue
                    t = [r.f.start,r.f.start+sum(r.f.gaps[:1]),r.f.end][rank]
                    before = t-ms*SEC//1000-r.v.start
                    count = sum(sum(r.v.gaps[:j])<before for j in range(len(r.v.gaps)+1))
                    counts[count] += 1
                print('before',len(sub),ms,rank,sorted(counts.items()),
                      'b1 ended',sum(r.v.end+ms*SEC//1000<r.f.end for r in sub))


def audit(bank,dev,test,detail=True):
    rules = ['original',('old',4),'repeat','start']
    if detail:
        rules += [('old',i) for i in (2,3,5)]+[('fixed',i) for i in (2,4,6)]
    for tags in (dev,test):
        old,new = [sample(bank,tags,rule) for rule in rules[:2]]
        print('original only and replacement only',
              [[r.v.line for r in a if r not in b] for a,b in [(old,new),(new,old)]])
        common = [r for r in old if r in new]
        print('intersection',len(common),delta(common))
        for tag in sorted({z.tag for z in old+new}):
            print('slope omit',tag,*(delta([r for r in group if r.tag!=tag]) for group in (old,new)))
        for rule in rules:
            train,rows = (sample(bank,t,rule) for t in (dev,tags))
            ctrl = isinstance(rule,tuple) or rule=='original'
            bad = sorted({c.line for r in rows for c in
                          (r.u,r.v,r.p,*r.prior,*([r.f] if ctrl else [])) if c.suspect()})
            print('panel',tags[0],rule,len(rows),'suspect',bad,
                  'slope',delta(rows) if ctrl else None,
                  'after',sum(z.f.start>=z.v.end for z in rows) if ctrl else None)
            if rule in rules[:4]:
                score(train,rows,ctrl,detail and rule=='start')
            if rule=='original' and detail:
                footprint(rows)
                if tags==DEV:
                    assert len(rows)==164 and abs(delta(rows)+.03858)<1e-5
                    assert sum(abs(z.v.d-z.p.d)<abs(z.v.d-z.f.d) for z in rows)==84


def split_delta(rows):
    (x,y),_ = matrices(rows,rows,5)
    for lag in (0,10,50):
        for rank in (0,1,2):
            def partial(r):
                if rank==0:
                    count = 1
                else:
                    t = r.f.start+sum(r.f.gaps[:rank-1])-lag*SEC//1000
                    count = sum(r.v.start+sum(r.v.gaps[:i])<t for i in range(1,len(r.v.gaps)+1))
                return (sum(r.v.gaps[:count])-sum(r.u.gaps[:count]))/SEC
            pre = np.array([partial(r) for r in rows])
            beta = fit(x,np.stack((pre,y-pre),axis=1))
            components = beta[3]-beta[4]
            assert abs(sum(components)-delta(rows))<1e-10
            print('partition',lag,rank,components.round(7).tolist())


def selections(bank):
    from fractions import Fraction
    original = sample(bank,DEV,'original')
    old = sample(bank,DEV,('old',4))
    both = [r for r in original if r in old]
    switches = [r for r in original+old if r not in both]
    assert len(both)==163 and len(switches)==5
    def edges(r):
        return r.u.line,r.v.line,r.p.line,r.f.line
    for s in switches:
        print('change',s.tag,edges(s),'b0 b1 a2 offset',
              s.u.d/SEC,s.v.d/SEC,(s.f.start-s.v.start)/SEC)
    cuts = sorted({Fraction(0),Fraction(1)}|{
        Fraction(r.f.start-r.v.start-r.u.d,r.v.d-r.u.d) for r in switches})
    assert cuts[0]==0 and cuts[-1]==1
    for x in sorted(set(cuts+[(u+v)/2 for u,v in zip(cuts,cuts[1:])])):
        members = [r for r in switches if r.f.start-r.v.start<(1-x)*r.u.d+x*r.v.d]
        print('fraction',str(x),round(float(x),8),[r.v.line for r in members],
              round(delta(both+members),8))
    vals = [delta(both+[r for i,r in enumerate(switches) if mask>>i&1]) for mask in range(32)]
    print('independent openings',min(vals),max(vals),sum(z>0 for z in vals))
    for pooled in (original,old):
        for flag in (1,0):
            group = [r for r in pooled if (r.v.role=='1')==flag]
            print('wearer',flag,len(group),delta(group))
        for shared in (False,True):
            keys = sorted({i for r in pooled for i in (edges(r) if shared else [r.v.line])})
            leave = [(delta([r for r in pooled if i not in (edges(r) if shared else [r.v.line])]),i)
                     for i in keys]
            print('delete all uses',shared,len(keys),min(leave),max(leave),sum(z>0 for z,i in leave))
    split_delta(original)
    split_delta(sample(bank,LATE,'original'))


def challenge(root,bank):
    ids = defaultdict(set)
    for r in read(root/'S19A/retagged.csv',S19):
        if r['Focal']=='1.0' and r['IDN']!='9999':
            ids[r['Tag'][2:5]].add(r['IDN'])
    train = sample(bank,DEV,'start')
    for test in (train,sample(bank,LATE,'start')):
        print('at onset',len(test))
        def gain_parts(testers,condition):
            result = []
            for tag,group,e in testers:
                hits = np.array([condition(r) for r in group])
                g = e[:,1]**2-e[:,2]**2
                result.append([len(group),hits.sum(),g[hits].sum()/len(g),g[~hits].sum()/len(g)])
            z = np.array(result).sum(axis=0)
            print('contribution',int(z[1]),(z[2:]/len(result)).round(9).tolist())
        folds = predictive(train,test,False)
        gain_parts(folds,lambda r:r.u.count!=r.v.count)
        gain_parts(folds,lambda r:r.u.count!=r.p.count)
        if test is train:
            # Reviewer check. Allocate the full date-balanced saving before refitting.
            parts = [(r,(err[1]**2-err[2]**2)/len(group)/len(folds))
                     for _,group,errors in folds for r,err in zip(group,errors)]
            single = [g for r,g in parts if r.v.line==3232]
            rest = [g for r,g in parts if r.u.count!=r.p.count and r.v.line!=3232]
            assert len(single)==1 and len(rest)==4
            net = sum(g for r,g in parts)
            shares = [float(sum(z)/net) for z in (single,rest)]
            assert .97421 < shares[0] < .97423 and .01491 < shares[1] < .01493
            print('share of net gain for 3232 and four other mismatches',shares)
        for tag,group,e in folds:
            for r,err in zip(group,e):
                if r.u.count!=r.p.count or r.v.line in (3232,3901,3906):
                    print('count mismatch or influential',r.tag,r.v.line,r.u.kind,r.v.kind,
                          r.u.count,r.p.count,r.v.count,err.round(6).tolist())
        all_losses = []
        blocked = []
        for tag in sorted({z.tag for z in test}):
            group = [z for z in test if z.tag==tag]
            known = [z for z in train if z.tag!=tag]
            (x,y),(a,b) = matrices(known,group,4)
            count = lambda rows: np.array([(r.u.count-1,r.p.count-r.u.count) for r in rows])
            def add_counts(m,z):
                return np.column_stack((m[:,:3],count(z),m[:,3]))
            xx,aa = add_counts(x,known),add_counts(a,group)
            losses = []
            for k in (3,4,5,6):
                error = b-aa[:,:k]@fit(xx[:,:k],y)
                losses.append([np.mean(error**2),np.mean(abs(error))])
            all_losses.append(losses)
            remain = [z for z in known if ids[z.tag[:3]].isdisjoint(ids[tag[:3]])]
            _,_,err = predictive(remain,group,False)[0]
            blocked.append([(err**2).mean(axis=0),abs(err).mean(axis=0)])
        print('history + count + count difference + past duration',
              np.mean(all_losses,axis=0).round(9).tolist())
        print('exclude shared wearers',np.mean(blocked,axis=0).round(9).tolist())
        for label,valid in [('same count',lambda r:r.u.count==r.p.count),
                            ('omit 10i',lambda r:r.u.kind!='10i'),
                            ('valid predictors',lambda r:all(not x.suspect() for x in (r.u,r.p,*r.prior))),
                            ('valid inputs',lambda r:all(not x.suspect() for x in (r.u,r.p,r.v,*r.prior))),
                            ('drop earlier 3232',lambda r:r.v.line!=3232),
                            ('drop later 3906',lambda r:r.v.line!=3906),
                            ('wearer',lambda r:r.v.role=='1')]:
            a,b = [[r for r in rows if valid(r)] for rows in (train,test)]
            print(label,len(a),len(b))
            score(a,b,False,False)


def bounds(y,d,w,threshold,loss):
    # Open sublevel set intersected with [0,1]. Return the two endpoints.
    if loss==2:
        a = w@(d*d)
        b = w@(y*d)
        c = w@(y*y)-threshold
        if a==0:
            return (0.,1.) if c<0 else (1.,0.)
        rad = b*b-a*c
        if rad<=0:
            return 1.,0.
        return max(0.,(b-rad**.5)/a),min(1.,(b+rad**.5)/a)
    # Absolute loss is linear between consecutive kinks.
    cuts = np.divide(y,d,where=d!=0,out=np.zeros_like(y))
    knots = np.unique(np.r_[0.,cuts[(cuts>0)&(cuts<1)],1.])
    values = np.abs(y[:,None]-d[:,None]*knots).T@w-threshold
    good = np.nonzero(values < -1e-13)[0]
    if not len(good):
        return 1.,0.
    def end(i,j):
        if j<0 or j>=len(knots):
            return knots[i]
        return knots[i]+(knots[j]-knots[i])*values[i]/(values[i]-values[j])
    return end(good[0],good[0]-1),end(good[-1],good[-1]+1)


def challenge_loss(bank,dev,later):
    sets = [('repeat','repeat',lambda r:True),('all','start',lambda r:True),
            ('equal','start',lambda r:r.u.count==r.p.count),
            ('wearer','start',lambda r:r.v.role=='1')]
    grid = np.linspace(0,1,1001)
    for name,rule,keep in sets:
        train,test = [[r for r in sample(bank,tags,rule) if keep(r)] for tags in (dev,later)]
        if min(len(train),len(test))<15:
            print('not enough',dev[0],name,len(train),len(test))
            continue
        pools = [predictive(train,group,False) for group in (train,test)]
        for model in ('direct','cue','history'):
            records = []
            for side,folds in enumerate(pools):
                err = np.concatenate([e for _,_,e in folds])
                peer = np.array([(r.p.d-r.u.d)/SEC for _,rows,_ in folds for r in rows])
                y = err[:,0]
                d = peer if model=='direct' else y-err[:,2 if model=='cue' else 1]
                mag = abs(y[:,None]-d[:,None]*grid)
                levels = [None]+[tag for tag,_,_ in folds] if len(folds)>1 else [None]
                info = []
                for omit in levels:
                    w = np.array([(tag!=omit)/len(rows) for tag,rows,_ in folds for r in rows])
                    w /= w.sum()
                    for power in (1,2):
                        derivative = w@(np.where(y==0,abs(d),-np.sign(y)*d) if power==1 else -2*y*d)
                        value = w@(abs(y)**power)
                        history = w@(abs(err[:,1])**power)
                        if omit is None:
                            info.append(round(float(derivative/value),7))
                        direct = w@(mag if power==1 else mag**2)
                        for harder in (False,True):
                            ref = min(value,history) if harder else value
                            for reduction in (0.,.01):
                                target = (1-reduction)*ref
                                lo,hi = bounds(y,d,w,target,power)
                                crossed = direct-target
                                assert np.all((crossed>=-1e-11)|((grid>=lo-1e-9)&(grid<=hi+1e-9)))
                                assert np.all((crossed<=1e-11)|((grid<=lo+1e-9)|(grid>=hi-1e-9)))
                                records.append((omit is not None,harder,reduction,lo,hi))
                print('relative slopes',dev[0],name,model,side,info)
            for harder in (False,True):
                intervals = []
                for omissions in (False,True):
                    for reduction in (0.,.01):
                        pairs = [(a,b) for omit,h,s,a,b in records if h==harder and s==reduction
                                 and (omissions or not omit)]
                        lo,hi = max(a for a,b in pairs),min(b for a,b in pairs)
                        intervals.append([round(float(lo),8),round(float(hi),8)] if hi-lo>1e-10 else None)
                print('joint',dev[0],name,model,'both baselines' if harder else 'repeat',intervals)


def timing(bank):
    from itertools import product
    for tags in (DEV,LATE):
        a,b = [sample(bank,tags,rule) for rule in ('original',('old',4))]
        for r in sorted(set(a)^set(b),key=lambda v:v.v.line):
            print('second outside minus end',r.v.line,(r.f.start+r.f.gaps[0]-r.v.end)/SEC)
        for ms in (0,10,50):
            for full in (False,True):
                results = []
                for z in (a,b):
                    kept = [r for r in z if r.f.start+r.f.gaps[0]+ms*SEC//1000<r.v.end
                            and (not full or r.v.start+r.v.gaps[0]+ms*SEC//1000<r.f.start)]
                    results.append((len(kept),delta(kept)))
                print('second mark and reciprocal',tags[0],ms,full,results)
        pairs = []
        for view in product(*[(t,OTHER[t]) if t in OTHER else (t,) for t in tags]):
            x,y = [delta(sample(bank,view,rule)) for rule in ('original',('old',4))]
            if x is not None and y is not None:
                pairs.append((x,y))
        print('views',tags[0],len(pairs),sum(x*y<0 for x,y in pairs),
              sum(x*y<0 and abs(x-y)>=.1 for x,y in pairs))


def donor_scores(train,test,exclude=None):
    """Absolute and squared loss for a fixed 7% update and seven rivals."""
    out = []
    pool = defaultdict(list)
    for r in train:
        pool[r.u.kind].append((r.tag,r.p.line,r.p.d/SEC))
    cache = {}
    for r in test:
        a = r.u.d/SEC
        b = r.v.d/SEC
        key = r.tag,r.u.kind
        if key not in cache:
            rows = [(t,i,x) for t,i,x in pool[r.u.kind] if t!=r.tag and
                    (exclude is None or exclude[r.tag[:3]].isdisjoint(exclude[t[:3]]))]
            if rows:
                targets = np.array([x for t,i,x in rows])
                dates = Counter(t for t,i,x in rows)
                freq = Counter(i for t,i,x in rows)
                weights = np.array([[1/len(rows) for _ in rows],
                                     [1/(len(freq)*freq[i]) for t,i,x in rows],
                                     [1/(len(dates)*dates[t]) for t,i,x in rows]])
                assert np.allclose(weights.sum(axis=1),1)
                cache[key] = targets,weights,np.median(targets),targets.mean()
            else:
                cache[key] = None
        donors = cache[key]
        if donors:
            targets,weights,mid,avg = donors
        else:
            targets,weights,mid,avg = np.array([a]),np.ones((3,1)),a,a
        own = r.prior[-1].d/SEC if r.prior else mid
        errors = abs(b-a-.07*(np.array([a,r.p.d/SEC,mid,avg,own])-a))
        rand = abs(b-a-.07*(targets-a))
        result = np.stack([np.r_[errors**power,weights@(rand**power)] for power in (2,1)])
        out.append((r,result,donors is not None))
    return out


def evaluate_donors(rows,role='all',repeat=False):
    by = defaultdict(list)
    eligible = 0
    for r,loss,support in rows:
        if repeat and r.u.kind!=r.v.kind:
            continue
        if role=='wearer' and r.v.role!='1':
            continue
        if role=='common' and r.u.kind!='1+1+3':
            continue
        by[r.tag].append(loss)
        eligible += support
    if len(by)<2:
        return None
    each = np.array([np.mean(group,axis=0) for group in by.values()])
    avg = each.mean(axis=0)
    leave = (each.sum(axis=0)-each)/(len(each)-1)
    gain = 1-avg[:,1:2]/avg
    margin = (leave[:,:,6]-leave[:,:,1]).min(axis=0)
    passes = (len(by)>=5 and min(gain[:,0])>=.01 and min(gain[:,2])>0 and
              min(gain[:,6])>0 and min(margin)>0)
    return sum(map(len,by.values())),eligible,len(by),avg,gain,margin,bool(passes)


def donors(root,bank):
    from itertools import product
    ids = defaultdict(set)
    for r in read(root/'S19A/retagged.csv',S19):
        if r['Focal']=='1.0' and r['IDN']!='9999':
            ids[r['Tag'][2:5]].add(r['IDN'])
    for alt in (False,True):
        primary = lambda tags: [OTHER.get(t,t) if alt else t for t in tags]
        train = sample(bank,primary(DEV),'start')
        for shared in (False,True):
            for side,tags in enumerate((DEV,LATE)):
                test = sample(bank,primary(tags),'start')
                observed = donor_scores(train,test,ids if shared else None)
                for role in ('all','wearer','common'):
                    for repeat in (False,True):
                        res = evaluate_donors(observed,role,repeat)
                        if res is None:
                            print('unsupported',alt,shared,side,role,repeat)
                            continue
                        n,eligible,d,avg,gain,margin,passed = res
                        print('donor',int(alt),int(shared),side,role,int(repeat),n,eligible,d,passed,
                              'relative',gain[:,[0,2,6]].round(6).tolist(),'leave',margin.round(8).tolist())
                        print('absolute losses',avg.round(9).tolist())
    # Every pairing of one tag per date in training and evaluation. These reuse encounters.
    def views(tags):
        return list(product(*[(t,OTHER[t]) if t in OTHER else (t,) for t in tags]))
    results = defaultdict(list)
    for roster in views(DEV):
        train = sample(bank,roster,'start')
        both = [donor_scores(train,train),donor_scores(train,sample(bank,LATE+[
            OTHER[t] for t in LATE if t in OTHER],'start'))]
        for side,sets in enumerate(([roster],views(LATE))):
            for choice in sets:
                data = [u for u in both[side] if u[0].tag in choice]
                for repeat in (False,True):
                    res = evaluate_donors(data,repeat=repeat)
                    assert res is not None
                    _,_,_,_,gain,margin,passed = res
                    results[side,repeat].append([passed,min(gain[:,0])>=.01,
                                                min(gain[:,2])>0,min(gain[:,6])>0,min(margin)>0])
    for key,vals in results.items():
        print('all panel views',key,len(vals),np.sum(vals,axis=0).tolist())


def coefficients(train,test):
    # Per-test-date sufficient statistics for comparing any shrinkage strength.
    groups = defaultdict(dict)
    for r in train:
        groups[r.u.kind][r.p.line] = (r.tag,r.p.d/SEC)
    result = defaultdict(list)
    cache = {}
    for r in test:
        key = r.tag,r.u.kind
        if key not in cache:
            cache[key] = (np.array([v for t,v in groups[r.u.kind].values() if t!=r.tag]),
                          np.array([s.p.d/SEC for s in train if s.tag!=r.tag and s.u.kind==r.u.kind]))
        vals,allvals = cache[key]
        y = (r.v.d-r.u.d)/SEC
        d = (r.p.d-r.u.d)/SEC
        supported = bool(len(vals))
        mid = np.median(allvals)-r.u.d/SEC if supported else 0
        u = vals-r.u.d/SEC if supported else np.zeros(1)
        c = np.array([y*y,2*y*d,-d*d,2*y*(d-mid),mid**2-d**2,
                      2*y*(d-u.mean()),(u*u).mean()-d*d])
        for t in (.07,.5,1.):
            loss = (y-t*d)**2
            rivals = [y*y,(y-t*mid)**2,np.mean((y-t*u)**2)]
            assert np.allclose((np.array(rivals)-loss)/t,c[1::2]+t*c[2::2],
                               atol=1e-10,rtol=0)
        for group,yes in [('all',True),('supported',supported),
                          ('equal',supported and r.p.count==r.u.count),
                          ('repeat',r.v.kind==r.u.kind)]:
            if yes:
                result[group,r.tag].append(c)
    return {k:(len(v),np.mean(v,axis=0)) for k,v in result.items()}


def possible(c,reduction,sub=True):
    # Solve strict inequalities on (0,1]. Equality boundaries are not wins.
    _,a,b,h,j,k,l = c
    if b>=0 or a<=0:
        return 1.,0.
    rad = a*a+4*b*reduction*c[0]
    if rad<=0:
        return 1.,0.
    lo,hi = (a-rad**.5)/(-2*b),min(1.,(a+rad**.5)/(-2*b))
    if sub:
        for i,slope in ((h,j),(k,l)):
            if slope>0:
                lo = max(lo,-i/slope)
            elif slope<0:
                hi = min(hi,-i/slope)
            elif i<=0:
                return 1.,0.
    return lo,hi


def intervals(c):
    center = c.mean(axis=0)
    others = (c.sum(axis=0)-c)/(len(c)-1)
    out = []
    for reduction in (0.,.01):
        lo,hi = possible(center,reduction)
        out.append((lo,hi))
        for v in others:
            x,y = possible(v,reduction)
            lo,hi = max(lo,x),min(hi,y)
        out.append((lo,hi))
    return out


def weights(bank):
    from itertools import product
    views = lambda tags: list(product(*[(t,OTHER[t]) if t in OTHER else (t,) for t in tags]))
    combos = defaultdict(list)
    omit_failure = defaultdict(Counter)
    for i,roster in enumerate(views(DEV)):
        train = sample(bank,roster,'start')
        for side,sets in enumerate(([roster],views(LATE))):
            test = sample(bank,sorted({t for z in sets for t in z}),'start')
            coeff = coefficients(train,test)
            for j,choice in enumerate(sets):
                for group in ('all','supported','equal','repeat'):
                    active = [coeff[group,t] for t in choice if (group,t) in coeff]
                    if len(active)<2:
                        continue
                    active_tags = [t for t in choice if (group,t) in coeff]
                    n = sum(row[0] for row in active)
                    by = np.stack([row[1] for row in active])
                    c = by.mean(axis=0)
                    limits = intervals(by)
                    for tag,v in zip(active_tags,by):
                        w = (by.sum(axis=0)-v)/(len(by)-1)
                        x,y = possible(w,0)
                        if y<=x+1e-10:
                            omit_failure[side,group][tag[:3]] += 1
                        if side==1 and i==j==0 and group in ('all','supported'):
                            print('leave',group,tag,np.round([x,y],7).tolist())
                    for reduction,(a,b) in zip((0.,.01),limits[::2]):
                        t = np.linspace(.0005,1,2000)
                        best = np.minimum.reduce([t*c[1]+t*t*c[2]-reduction*c[0],
                                                  t*c[3]+t*t*c[4],t*c[5]+t*t*c[6]])
                        assert not np.any((best>1e-12)&((t<a-1e-10)|(t>b+1e-10)))
                        assert not np.any((best< -1e-12)&(t>a+1e-10)&(t<b-1e-10))
                    if i==0 and j==0:
                        print('coefficient',side,group,n,len(active),c.round(9).tolist())
                        print('limits',side,group,[[round(float(a),7),round(float(b),7)]
                                                 if b-a>1e-10 else None for a,b in limits])
                    tested = [max(u,u+v)>1e-12 for u,v in ((c[3],c[4]),(c[5],c[6]))]
                    combos[side,group].append([n,len(active),*tested,
                        *[b-a>1e-10 for a,b in limits],c[3],c[5]])
    for key,vals in combos.items():
        a = np.array(vals)
        print('failed separately after omitting',key,omit_failure[key])
        print('feasible',key,len(vals),'min n and dates',a[:,:2].min(axis=0).astype(int).tolist(),
              'counts',a[:,2:8].sum(axis=0).astype(int).tolist(),
              'derivatives',np.array([a[:,-2:].min(axis=0),a[:,-2:].max(axis=0)]).round(7).tolist())


def main(root):
    bank = candidates(dataset(root,False))
    audit(bank,DEV,LATE)
    audit(bank,*[[OTHER.get(t,t) for t in tags] for tags in (DEV,LATE)],detail=False)
    fixed = candidates(dataset(root,True))
    for rule in ('original',('old',4),'repeat','start'):
        a,b = [sample(k,DEV,rule) for k in (bank,fixed)]
        def used(group):
            return {(r.tag,r.u,r.v,r.p,r.f if rule not in ('start','repeat') else None,r.prior)
                    for r in group}
        print('REC changes',rule,len(used(a)^used(b)))
        if used(a)!=used(b):
            score(b,b,rule in ('original',('old',4)),False)

    selections(bank)
    challenge(root,bank)
    timing(bank)
    donors(root,bank)
    weights(bank)
    challenge_loss(bank,DEV,LATE)
    challenge_loss(bank,*[[OTHER.get(t,t) for t in tags] for tags in (DEV,LATE)])


if __name__=='__main__':
    main(Path(sys.argv[1]))
