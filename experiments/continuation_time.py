"""Forecast marked waits after a prefix. All chronology uses integer ticks."""
from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np


DEV = '106a 114b 119b 061b 078a 085a 090b'.split()
LATER = '091b 097a 100b 115b 133b 134a 103a'.split()
OTHER = dict(zip('106a 119b 078a 090b 091b 100b 133b'.split(),
                 '106b 119a 078c 090a 091a 100a 133a'.split(),strict=True))
S19A = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
S01 = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
SEC = 10**22
LIMIT = SEC*3//5
H = 1.5


def read(path,digest):
    if not __debug__ or path.is_symlink() or not path.is_file() or path.stat().st_size>16_000_000:
        raise ValueError('Check data and interpreter options')
    blob = path.read_bytes()
    if sha256(blob).hexdigest()!=digest:
        raise ValueError('Check release')
    return DictReader(blob.decode().splitlines())


def ticks(s):
    v = Decimal(s)*SEC
    assert int(v)==v
    return int(v)


class Mark(NamedTuple):
    i: int
    tag: str
    rec: str
    role: int
    t: int
    typ: str
    n: int
    gaps: tuple

    @property
    def history(self):
        return self.gaps[:self.n-1]

    @property
    def end(self):
        return self.t+sum(self.history)

    def duplicate(self,other):
        return self.n==other.n and all(abs(x-y)*500<SEC for x,y in zip(self.history,other.history))

    def truncated(self,deadline):
        # Red-team only. Keep the historical type while varying the putative end.
        if self.end<=deadline:
            return self
        t = self.t
        for j,g in enumerate(self.history):
            t += g
            if t>deadline:
                return self._replace(n=j+1,gaps=self.gaps[:j])
        raise AssertionError('End beyond last gap')


def data(root):
    recs = defaultdict(set)
    for r in read(root/'S01/sperm-whale-dialogues.csv',S01):
        recs[r['REC'][2:6],ticks(r['TsTo'])].add(r['REC'])
    restored = Counter()
    wearers = defaultdict(set)
    series = defaultdict(list)
    for i,r in enumerate(read(root/'S19A/retagged.csv',S19A),2):
        tag,rec,role = r['Tag'][2:],r['REC'],int(r['Whale'])
        assert (r['Focal']=='1.0')==(role==1)
        if role==1 and r['IDN']!='9999':
            wearers[tag[:3]].add(r['IDN'])
        t,n = ticks(r['TsTo']),int(r['nClicks'])
        if rec=='sw061b00':
            rec, = recs[tag,t]
            restored[rec] += 1
        gaps = tuple(ticks(r[f'ICI{j}']) for j in range(1,41))
        # History and mark reconstruction use different conventions for malformed rows.
        series[tag,rec].append(Mark(i,tag,rec,role,t,r['guy_coda_type'],n,gaps))
    assert sorted(restored.values())==[40,74,724]
    return series,wearers


class Pair(NamedTuple):
    b: Mark
    a: Mark
    older: Mark | None
    target: Mark


def eligible(before,current):
    prev = [r for r in before if r.role==current.role]
    boundary = current.t-SEC//2
    if not prev or not 0<current.t-prev[-1].t<=15*SEC:
        return 'prior',None
    b = prev[-1]
    if any(v.end>boundary for v in prev):
        return 'unfinished',None
    bank = [r for r in before if r.role!=b.role and r.typ==b.typ
            and r.t>=b.t and r.end<=boundary]
    if not bank:
        return 'cue',None
    key = lambda r:(r.end,r.i)
    a = max(bank,key=key)
    if a.duplicate(b):
        return 'duplicate',None
    other = [r for r in before if r.role==a.role and r.typ==a.typ
             and 0<b.t-r.t<=60*SEC and r.end<=b.t-SEC//2]
    return 'kept', Pair(b,a,max(other,key=key,default=None),current)


def identity(e):
    if e:
        return e.b.i,e.a.i,e.older.i if e.older else None


def build(root):
    series,names = data(root)
    groups = defaultdict(list)
    flags = defaultdict(Counter)
    changes = []
    for (tag,rec),calls in series.items():
        past = []
        for u in sorted(calls,key=lambda v:(v.t,v.i)):
            why,e = eligible(past,u)
            flags[tag][why] += 1
            if e:
                groups[tag].append(e)
            # Reconstruct the visible past without using a future end as a veto.
            if any(r.end>u.t for r in past):
                clipped = [r.truncated(u.t) for r in past]
                _,other = eligible(clipped,u)
                if identity(e)!=identity(other):
                    changes.append((tag,u.i,identity(e),identity(other)))
            past.append(u)
    panels = []
    for alt in (False,True):
        swap = lambda seq:[OTHER.get(t,t) if alt else t for t in seq]
        dev = swap(DEV)
        for k,tags in enumerate((dev,swap(LATER))):
            label = ('alt-' if alt else '')+('later' if k else 'earlier')
            stages = sum((flags[t] for t in tags),Counter())
            count = [len(groups[t]) for t in tags]
            print(label,tags,count,dict(stages))
            assert sum(count)==[[490,110],[465,67]][alt][k]
            panels.append((label,tags,dev))
    print('history changes',changes)
    return panels,groups,names


def issue(c):
    # No final count, duration or label needed.
    first = c.gaps[0] if c.gaps else 0
    return (first,False) if 0<first<=LIMIT else (LIMIT,True)


def waits(c):
    g,_ = issue(c)
    end = 0
    result = []
    for j,d in enumerate(c.gaps[:4]):
        if d<=0:
            break
        end += d
        if j>0:
            result.append(min(H,(end-g)/SEC))
    return np.array(result+[H]*(3-len(result))),len(result)


def pace(c,b1):
    g,timed = issue(c)
    current,timeout = issue(b1)
    y,_ = waits(c)
    if timed or timeout:
        return y
    return np.where(y>=H,H,np.minimum(H,y*np.sqrt(current/g)))


def bucket(e):
    g,out = issue(e.target)
    b,miss = issue(e.b)
    if out or miss:
        return 3
    return 0 if 5*g<4*b else 2 if 4*g>5*b else 1


def matched(x,y):
    i,a = issue(x)
    j,b = issue(y)
    return a==b and 4*j<=5*i and 4*i<=5*j


class Library:
    def __init__(self,events):
        self.by_type = defaultdict(Counter)
        self.by_bin = defaultdict(Counter)
        self.pool = Counter()
        self.donors = defaultdict(dict)
        for e in events:
            t = e.b.typ
            hit = e.target.typ==t
            self.pool[hit] += 1
            self.by_type[t][hit] += 1
            self.by_bin[t,bucket(e)][hit] += 1
            self.donors[t][e.a.i] = e.a

    def forecast(self,e):
        t = e.b.typ
        freq = self.by_type.get(t,self.pool)
        sub = self.by_bin[t,bucket(e)]
        p0 = (freq[True]+1)/(sum(freq.values())+2)
        p = (sub[True]+5*p0)/(sum(sub.values())+5)
        refs = list(self.donors[t].values())
        close = [c for c in refs if matched(c,e.a)]
        ndays = len({c.tag for c in refs})
        own = pace(e.b,e.target)

        def pull(goal,confidence=p):
            return own+.07*confidence*(goal-own)

        def matrix(calls,scaled=False):
            if not calls:
                return np.array([own])
            return np.array([pace(c,e.target) if scaled else waits(c)[0] for c in calls])

        a = waits(e.a)[0]
        dm = matrix(refs)
        preds = dict(repeat=waits(e.b)[0],pace=own,actual=pull(a),constant=pull(a,1),
                     base_rate=pull(a,p0),center=pull(dm.mean(0)),donor=pull(dm),
                     scaled=pull(pace(e.a,e.target)),scaled_donor=pull(matrix(refs,True)))
        if len({c.tag for c in close})>=2:
            preds['matched'] = pull(matrix(close).mean(0))
        if e.older:
            preds['older'] = pull(waits(e.older)[0])
        return p0,p,ndays,preds


class Result(NamedTuple):
    e: Pair
    p0: float
    p: float
    days: int
    pred: dict
    y: np.ndarray
    count: int

    def loss(self,k):
        # Expected loss over distinct donor rows, retaining three coordinates.
        gap = np.atleast_2d(self.pred[k])-self.y
        return np.array([(gap*gap).mean(0),abs(gap).mean(0)])

    def bounds(self,relax=False):
        # Donor loss minus actual loss. On the missing suffix its extrema
        # occur at the vertices of the order simplex.
        m = np.count_nonzero(self.y<H) if relax else self.count
        lower = self.y[m-1] if m else 0.
        diffs = []
        for j in range(m,4):
            y = self.y.copy()
            y[m:j] = lower
            y[j:] = H
            d = self.pred['donor']
            a = self.pred['actual']
            diffs.append(np.mean((d-y)**2)-np.mean((a-y)**2))
        return np.array([min(diffs),max(diffs)])


def issue_all(tags,train,groups,names,disjoint=False):
    forecasts = []
    for tag in tags:
        allowed = [t for t in train if t[:3]!=tag[:3] and
                   (not disjoint or names[t[:3]].isdisjoint(names[tag[:3]]))]
        lib = Library([e for t in allowed for e in groups[t]])
        for e in groups[tag]:
            p0,p,days,pred = lib.forecast(e)
            g,late = issue(e.target)
            # Replace every unobserved field and the entire future suffix.
            prefix = e.target._replace(typ='',n=-1,gaps=((LIMIT+1 if late else g),1,1,1))
            p00,pp,days2,other = lib.forecast(e._replace(target=prefix))
            assert (p0,p,days)==(p00,pp,days2) and pred.keys()==other.keys()
            assert all(np.array_equal(pred[k],other[k]) for k in pred)
            forecasts.append((e,p0,p,days,pred))
    return [Result(e,a,b,d,v,*waits(e.target)) for e,a,b,d,v in forecasts]


def avg(a,tags):
    return np.array([a[tags==t].mean(0) for t in dict.fromkeys(tags)])


def fmt(a):
    return ' '.join('%.10g'%v for v in np.asarray(a).flatten())


def compare(title,rows,keys,real='actual',detail=False,alt=False):
    if not rows:
        print(title,'none')
        return False
    tags = np.array([r.e.target.tag for r in rows])
    dates = list(dict.fromkeys(tags))
    raw = {k:np.array([r.loss(k) for r in rows]) for k in [real,*keys]}
    dated = {k:avg(a,tags) for k,a in raw.items()}
    risk = dated[real].mean((0,2))
    print(title,len(rows),len(dates),real,fmt(risk))
    passed = len(dates)>=5
    for k in keys:
        losses = dated[k].mean((0,2))
        dif = dated[k]-dated[real]
        delta = dif.mean(2)
        gain = delta.mean(0)
        passed &= bool(np.all(gain>0))
        rel = gain/np.where(losses==0,np.nan,losses)
        if title=='main' and k in ('repeat','pace') and not alt:
            passed &= bool(np.all(rel>=.01))
        print('against',k,'loss',fmt(losses),'saved %',fmt(100*rel))
        if detail and k in ('pace','donor'):
            print('by mark gains',k,fmt(dif.mean(0)))
            if k=='donor':
                passed &= bool(np.min(dif.mean(0)[0,[0,2]])>0)
            for tag,d in zip(dates,delta):
                print('day',k,tag,sum(tags==tag),fmt(d))
            if len(dates)<2:
                continue
            omit = (delta.sum(0)-delta)/(len(dates)-1)
            if k=='donor':
                passed &= bool(omit[:,0].min()>0)
            print('drop day',k,fmt(omit.min(0)),fmt(omit.max(0)))
            for t in ('061b','103a','091a','091b'):
                if t in dates:
                    print('without',t,k,fmt(omit[dates.index(t)]))
            per = (raw[k]-raw[real]).mean(2)
            drops = []
            for j,t in enumerate(dates):
                group = per[tags==t]
                if len(group)==1:
                    drops.append(omit[j])
                else:
                    drops.extend(gain+(delta[j]-group)/((len(group)-1)*len(dates)))
            print('drop one',k,fmt(np.min(drops,0)),fmt(np.max(drops,0)))
            miss = rows[per[:,0].argmin()]
            print('worst',k,miss.e.target.i,'mse gain',fmt(per[:,0].min()),
                  'Y',fmt(miss.y),'pred',fmt(miss.pred[real]))
    return passed


def describe(rows):
    tags = np.array([r.e.target.tag for r in rows])
    truth = np.array([int(r.e.target.typ==r.e.b.typ) for r in rows])
    prob = np.array([[r.p0,r.p] for r in rows])
    brier = avg((prob-truth[:,None])**2,tags).mean(0)
    print('repeat',truth.sum(),'brier',fmt(brier))
    for k in range(4):
        active = np.array([bucket(r.e)==k for r in rows])
        if active.any():
            print('bin',k,active.sum(),truth[active].sum(),'mean p',fmt(prob[active,1].mean()))
    print('timeout',sum(issue(r.e.target)[1] for r in rows),
          'capped',fmt(np.sum([r.y==H for r in rows],axis=0)),
          'counts',dict(Counter(r.count for r in rows)))
    a = np.array([r.pred['pace'] for r in rows])
    y = np.array([r.y for r in rows])
    x = np.array([waits(r.e.a)[0] for r in rows])-a
    den = avg(x*x,tags).mean()
    w = np.clip(avg((y-a)*x,tags).mean()/den,0,1) if den else 0
    print('best constant and mse',fmt([w,avg((y-a-w*x)**2,tags).mean()]))
    print('bounds nominal / relaxed',*[fmt(avg(np.array([r.bounds(z) for r in rows]),tags).mean(0))
                                          for z in (False,True)])
    return brier[1]<brier[0]


def run(root,option):
    panels,groups,names = build(root)
    if option=='--roster':
        return
    decisions = []
    for label,tags,train in panels:
        rows = issue_all(tags,train,groups,names)
        print('panel',label)
        ok = describe(rows)
        main = compare('main',rows,['repeat','pace','center','donor'],detail=True,alt=label.startswith('alt-'))
        gate = compare('weighting',rows,['constant','base_rate']) and ok
        hard = []
        for k in ('older','matched'):
            hard.append(compare(k,[r for r in rows if k in r.pred],[k]))
        for days in (1,2):
            compare('donor dates '+str(days),[r for r in rows if r.days>=days],['donor','center'])
        compare('wearer',[r for r in rows if r.e.target.role==1],['pace','donor'])
        compare('pace scaled',rows,['pace','scaled_donor'],'scaled')
        compare('separate known wearers',issue_all(tags,train,groups,names,True),['pace','donor'])
        print('checks main weighting harder',bool(main),bool(gate),bool(all(hard)))
        decisions.append(main and gate and all(hard))
        if option=='--rows':
            for r in rows:
                print('case',label,r.e.target.tag,r.e.b.i,r.e.a.i,r.e.target.i,r.days,
                      fmt([r.p0,r.p]),fmt(r.y),fmt(r.pred['actual']),fmt(r.loss('donor')))
    print('passes',bool(all(decisions)))


if __name__=='__main__':
    args = sys.argv[1:]
    if len(args) not in (1,2) or (len(args)==2 and args[1] not in ('--roster','--rows')):
        raise SystemExit('continuation_time.py DATA [--roster | --rows]')
    run(Path(args[0]),args[1] if len(args)==2 else None)
