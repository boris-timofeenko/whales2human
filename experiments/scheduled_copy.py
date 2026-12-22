"""A signed pitch forecast issued at an opening and on a delayed schedule."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal as D
from hashlib import sha256
from math import ceil, comb, floor, log
from pathlib import Path
from struct import unpack_from
import sys
import zlib
from typing import NamedTuple

import numpy as np


EARLY = '106a 114b 119a 061b 078a 085a 090a'.split()
LATE = '091a 097a 100b 103a 115b 134a'.split()
ALL = EARLY+LATE
DIALOGUE = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
RETAG = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
MANIFEST = '5c56d07e72de4f82177781ab387220cd3ed0ee7da5e1f939d237383cb278ce35'
# Usable tenths, truncated at end of record or 30 s before W02 flags.
RELEASE = dict(zip(EARLY[:6],(30655,23390,33470,26830,35600,34260),strict=True))
TICKS = dict(zip(ALL,(306250,233600,334400,268000,355700,342300,397958,
                      403041,265737,382230,446952,94948,261749),strict=True))
CUT = D('.4')
STEP = log(1.10)


def checked(path,pin):
    if not __debug__ or path.is_symlink() or not path.is_file() or path.stat().st_size>64_000_000:
        raise ValueError('Check input and interpreter options')
    blob = path.read_bytes()
    if sha256(blob).hexdigest()!=pin:
        raise ValueError('Check release')
    return blob


class Call(NamedTuple):
    i: int
    rec: str
    role: int
    t: D
    gap: D


def gap(v):
    x = D(v or 0)
    return x if 0<x<CUT else CUT


def update(a,b):
    return int(a-b>=D('.01'))-int(b-a>=D('.01'))


def tables(root):
    cross = defaultdict(list)
    raw = checked(root/'S01/sperm-whale-dialogues.csv',DIALOGUE)
    for r in DictReader(raw.decode().splitlines()):
        cross[r['REC'][2:6],D(r['TsTo'])].append((r['REC'],int(r['Whale']),gap(r['ICI1'])))
    names,starts,clicks = defaultdict(set),defaultdict(list),defaultdict(list)
    rows = checked(root/'S19A/retagged.csv',RETAG)
    restored = Counter()
    for i,r in enumerate(DictReader(rows.decode().splitlines()),2):
        tag = r['Tag'][2:]
        if r['Focal']=='1.0' and r['IDN']!='9999':
            names[tag[:3]].add(r['IDN'])
        if tag not in ALL:
            continue
        t,rec,role = D(r['TsTo']),r['REC'],int(r['Whale'])
        assert (r['Focal'],role==1) in (('1.0',True),('0.0',False))
        if rec=='sw061b00':
            opts = {v[0] for v in cross[tag,t]}
            assert len(opts)==1
            rec = opts.pop()
            restored[rec] += 1
        starts[tag].append(Call(i,rec,role,t,gap(r['ICI1'])))
        clicks[tag].append((t,i))
        for j in range(1,41):
            delta = D(r[f'ICI{j}'] or 0)
            if delta<=0:
                break
            t += delta
            clicks[tag].append((t,i))
    assert sorted(restored.values())==[40,74,724]
    return starts,clicks,names,cross


class Trial(NamedTuple):
    tag: str
    a: Call
    b: Call
    d: D
    h: D
    free: bool
    credit: bool
    agrees: bool

    @property
    def x(self):
        return update(self.a.gap,self.b.gap)

    def positions(self):
        t = self.b.t
        return t,t+self.d,t+self.h,t-self.d-self.h-3,t-self.d-3


def free(marks,t,skip=None):
    k = bisect_left(marks,(t-D('1.5'),))
    end = bisect_right(marks,(t+CUT,10**9))
    return all(i==skip for _,i in marks[k:end])


def schedule(root):
    starts,marks,names,cross = tables(root)
    trials = []
    counts = Counter()
    for tag in ALL:
        calls = sorted(starts[tag],key=lambda x:(x.t,x.i))
        clicks = sorted(marks[tag])
        n = Counter(u.t for u in calls)
        last = {}
        stop = D(0)
        kept = []
        counts['starts'] += len(calls)
        counts['marks'] += len(clicks)
        for b in calls:
            if b.role<=1:
                continue
            counts['outside'] += 1
            t,key = b.t,(b.rec,b.role)
            a = last.get(key)
            last[key] = b
            if not a or max(n[t],n[a.t])>1 or not 3<=t-a.t<=10:
                continue
            counts['period'] += 1
            d = D(floor((t-a.t)*10+D('.5')))/10
            if t-d<D('18.5') or (t+D('11.4'))*10>=TICKS[tag]:
                continue
            counts['coverage'] += 1
            if not free(clicks,t,b.i):
                continue
            counts['clean'] += 1
            if t-D('1.4')<stop:
                continue
            stop = t+D('11.4')
            # From here the anchor is irrevocable, including occupied controls.
            h = d
            while not free(clicks,t+h) and h+D('.5')<=10:
                h += D('.5')
            clear = free(clicks,t+h)
            left,right = cross[tag,a.t],cross[tag,t]
            ok = len(left)==len(right)==1 and left[0][1]==right[0][1]>1
            agrees = ok and update(left[0][2],right[0][2])==update(a.gap,b.gap)
            trial = Trial(tag,a,b,d,h,clear,ok,agrees)
            kept.append(trial)
        trials.extend(kept)
        print(tag,'kept shorter longer clear clear-X clear-first-X',
              len(kept),sum(e.x>0 for e in kept),sum(e.x<0 for e in kept),
              sum(e.free for e in kept),sum(e.free and e.x!=0 for e in kept),
              sum(e.free and e.x!=0 and e.h==e.d for e in kept))
    print('stages',dict(counts))
    assert [sum(e.tag==t for e in trials) for t in ALL]==[3,3,9,129,17,36,40,14,6,18,15,8,6]
    assert sum(e.free for e in trials)==260 and sum(abs(e.x) for e in trials)==106
    for panel in [EARLY,LATE]:
        group = [e for e in trials if e.tag in panel]
        print('diagnostic',panel[0],'P0 and P history overlap with real target',
              sum(e.d<=D('6.7') for e in group),sum(e.h<=D('6.7') for e in group))
        print('other series through B+1.4',sum(not free(sorted(marks[e.tag]),e.b.t+1,e.b.i)
                                              for e in group))
    return starts,names,trials


def sensor(tag,root):
    # Only the three named numeric arrays, never objects or scripts.
    manifest = checked(Path(__file__).with_name('translator')/'sensors.sha256',MANIFEST)
    [(pin,name)] = [(h,f) for h,f in map(str.split,manifest.decode().splitlines()) if f[5:9]==tag]
    data = checked(root/'S06'/name,pin)
    assert data[126:128]==b'IM'
    arrays = {}
    pos = 128
    while pos<len(data):
        kind,size = unpack_from('<2I',data,pos)
        buf = data[pos:pos+8+size]
        pos += 8+size
        if kind==15:
            r = zlib.decompressobj()
            buf = r.decompress(buf[8:],100_000_000)
            assert r.eof and not r.unused_data
        assert unpack_from('<I',buf)[0]==14
        assert unpack_from('<2I',buf,24)==(5,8)
        small = unpack_from('<H',buf,42)[0]
        if small:
            key,start = buf[44:44+small],48
        else:
            width = unpack_from('<I',buf,44)[0]
            key,start = buf[48:48+width],48+((width+7)//8)*8
        if key not in (b'p',b'pitch',b'fs'):
            continue
        assert key not in arrays
        kind,size = unpack_from('<2I',buf,start)
        if key==b'fs' and kind==65538:
            arrays[key] = np.asarray([size])
        else:
            assert kind==9 and size%8==0
            arrays[key] = np.frombuffer(buf,dtype='<f8',count=size//8,offset=start+8)
    rate = D(str(arrays[b'fs'].item()))
    pressure,pitch = arrays[b'p'],arrays[b'pitch']
    assert rate==(D('12.5') if tag=='134a' else 10)
    assert len(pressure)==len(pitch)
    assert min(floor(10*len(pitch)/rate),10*(RELEASE.get(tag,10**6)-30))==TICKS[tag]
    return rate,pressure,np.degrees(pitch)


def path(pitch,rate,u,n):
    ticks = [ceil(rate*(u+D(j)/10)) for j in range(n)]
    assert 0<=ticks[0] and ticks[-1]<len(pitch) and ticks[-1]<rate*(u+D(n)/10)
    return np.log1p(np.abs(np.diff(pitch[ticks])).sum())


def history(e,t,u,rate,pressure,pitch,lists):
    # t on the annotation clock, u the corresponding sensor position.
    pre = path(pitch,rate,u-D('1.4'),10)
    prior = path(pitch,rate,u-D('5.4'),50)
    i,j = floor((u-CUT)*rate),floor((u-D('5.4'))*rate)
    assert 0<=j<i<len(pitch)
    z = [pre,prior,pitch[i]-pitch[j],pressure[i],(pressure[i]-pressure[j])/5]
    for times in lists:
        r = bisect_left(times,t)
        z.extend([r-bisect_left(times,t-5),r-bisect_left(times,t-30),
                  float(min(10,t-times[r-1])) if r else 10.])
    return z+[float(e.d),float(e.a.gap)]


def measure(trials,starts,root):
    # -0.1 s is deliberately anticipatory. Each shift gets new history fits.
    variants = {s:([],[]) for s in (0,-1,1)}
    for tag in ALL:
        rate,p,pitch = sensor(tag,root)
        group = [e for e in trials if e.tag==tag]
        print('diagnostic',tag,'earliest, latest times and final pressure above five',
              min(e.positions()[3]-D('5.4') for e in group),
              max(e.positions()[2]+D('1.4') for e in group),
              float(np.flatnonzero(p>5)[-1])/float(rate))
        lists = [sorted(a.t for a in starts[tag] if (a.role==1)==wearer)
                 for wearer in (True,False)]
        for e in trials:
            if e.tag!=tag:
                continue
            for shift,(features,outcomes) in variants.items():
                z,y = [],[]
                for t in e.positions():
                    u = t+D(shift)/10
                    x = history(e,t,u,rate,p,pitch,lists)
                    # Hide readings after u-.4 and all onsets at t and later.
                    end = 1+floor((u-CUT)*rate)
                    prefix = [[a for a in times if a<t] for times in lists]
                    assert x==history(e,t,u,rate,p[:end],pitch[:end],prefix)
                    z.append(x)
                    y.append(path(pitch,rate,u+CUT,10)-x[0])
                features.append(z)
                outcomes.append(y)
    assert all(np.isfinite(v).all() for pair in variants.values() for v in pair)
    return variants


def predict(tags,names,z,y,verbose):
    pred = np.zeros_like(y)
    for tag in ALL:
        train = [k for k in EARLY if k!=tag and names[k[:3]].isdisjoint(names[tag[:3]])]
        assert len(train)>=3
        if verbose:
            print('train',tag,*train)
        select = np.isin(tags,train)
        w = np.array([1/(len(train)*np.count_nonzero(tags==t)) for t in tags[select]])
        assert abs(sum(w)-1)<1e-12
        x,r = z[select,0],y[select,0]
        mu = w@x
        sd = np.sqrt(w@((x-mu)**2))
        sd[sd<1e-10] = 1
        a = (x-mu)/sd
        beta = np.linalg.solve((a.T*w)@a+.05*np.eye(len(sd)),a.T@(w*(r-w@r)))
        pred[tags==tag] = w@r + ((z[tags==tag]-mu)/sd)@beta
    assert np.isfinite(pred).all()
    return pred


def scores(label,panel,tags,x,res,subset,free,full=False):
    # Every position gets identical test cases and weights.
    keys = [k for k in panel if np.any((tags==k)&subset)]
    signed = [k for k in keys if np.any((tags==k)&subset&(x!=0))]
    print(label,'rows',int(np.count_nonzero(np.isin(tags,keys)&subset)),
          'dates',len(keys),'informative',len(signed))
    if len(signed)<4:
        print('abstain')
        return
    levels = []
    bounds = []
    for k in keys:
        mask = (tags==k)&subset
        z,r = x[mask,None],res[mask]
        risk = (r*r).mean(axis=0)
        a,b = (z*r).mean(axis=0),(z*z).mean()
        gain = 2*STEP*a-STEP**2*b
        assert np.allclose(gain,risk-((r-STEP*z)**2).mean(axis=0))
        levels.append((risk,a,np.full(5,b),gain))
        m = mask&(x!=0)
        if k in signed:
            s = x[m]*(res[m,0]-res[m,2])
            credit = np.where(free[m],.5+.5*np.sign(s),0.)
            bounds.append((credit.mean(),(credit+(~free[m])).mean()))
        if full:
            print('date',k,'riskB %.9f'%risk[0],'gains',*['%.9f'%v for v in gain])
    risk,a,b,gain = np.mean(levels,axis=0)
    rel = gain[0]/risk[0]
    best = max(0,a[0])/b[0]
    disc = a[0]**2-.01*risk[0]*b[0]
    span = 'empty'
    if a[0]>0 and disc>=0:
        span = '[%.8f,%.8f]'%((a[0]-disc**.5)/b[0],(a[0]+disc**.5)/b[0])
    diff = gain[0]-gain[2]-gain[3]+gain[4]
    print('risk',*['%.9f'%v for v in risk])
    print('gain',*['%.9f'%v for v in gain],'B-P-R+S %.9f'%diff)
    print('a',*['%.9f'%v for v in a],'b %.9f'%b[0])
    print('B rel %.6f%% best step %.9f best rel %.6f%% 1pct'%(100*rel,best,100*best*a[0]/risk[0]),span)
    date = np.asarray(levels)[:,3,0]
    omit = (date.sum()-date)/(len(date)-1)
    n = np.count_nonzero(date)
    wins = np.count_nonzero(date>0)
    tail = sum(comb(n,j) for j in range(wins,n+1))/2**int(n)
    print('B wins',wins,'of',n,'sign tail %.7f'%tail,'omissions %.9f %.9f'%(omit.min(),omit.max()))
    print('free rank bounds %.9f %.9f'%tuple(np.mean(bounds,axis=0)))
    return rel>=.01 and min(omit)>0, gain[0]>max(0,max(gain[1:])) and diff>0


def refit_check(root,trials,tags,names,z,y,r):
    # After-score check, only the two first gaps can change. See derivation.
    step = D('.002')
    err = float(step)
    source = checked(root/'S19A/retagged.csv',RETAG)
    selected = {c.i for e in trials for c in (e.a,e.b)}
    assert len(selected)==2*len(trials)
    gap0 = {i:D(row['ICI1']) for i,row in enumerate(DictReader(source.decode().splitlines()),2)
            if i in selected}
    assert min(gap0.values())>step
    choices,greedy = [],[]
    witness = z.copy()
    for i,e in enumerate(trials):
        a,b = gap0[e.a.i],gap0[e.b.i]
        opts = {}
        for change in (D(0),-step,step):
            aa,bb = min(CUT,a+change),min(CUT,b-change)
            opts.setdefault(update(aa,bb),float(aa))
        assert e.x in opts and max(opts)-min(opts)<=1
        choices.append(list(opts))
        x = max(opts,key=lambda k:2*STEP*k*r[i,0]-(STEP*k)**2)
        greedy.append(x)
        witness[i,:,-1] = opts[x]

    norm = np.linalg.norm
    contrast = np.array([1.,0.,-1.,-1.,1.])
    limits = []
    for tag in LATE:
        test = tags==tag
        train = [k for k in EARLY if names[k[:3]].isdisjoint(names[tag[:3]])]
        select = np.isin(tags,train)
        w = np.array([1/(len(train)*np.count_nonzero(tags==t)) for t in tags[select]])
        # X excludes the A gap. A is centered and weighted but unscaled.
        x = z[select,0,:-1]
        sd = np.sqrt(w@((x-w@x)**2))
        a = z[select,0,-1]
        A = np.sqrt(w)*(a-w@a)
        assert np.min(sd)>1e-10 and norm(A)>err+1e-10
        X = np.sqrt(w[:,None])*(x-w@x)/sd
        Y = np.sqrt(w)*(y[select,0]-w@y[select,0])
        K = np.linalg.solve(X.T@X+.05*np.eye(len(sd)),X.T)
        M = np.eye(len(w))-X@K
        Q = M+.05*np.eye(len(w))
        g = M@Y
        den = A@Q@A
        gamma = (A@g)/den
        H = np.einsum('ijk,j->ik',z[test,:,:-1],contrast)/sd
        L = H@K
        q = r[test]@contrast
        assert np.allclose(q,y[test]@contrast-L@(Y-A*gamma),atol=1e-10,rtol=0.)
        lower = den-2*err*norm(Q@A)
        assert lower>0
        G = (err*norm(g)+abs(gamma)*(2*err*norm(Q@A)+1.05*err**2))/lower
        slack = err*norm(L,axis=1)*(abs(gamma)+G)+np.abs(L@A)*G
        limits.append(np.mean([max(k*v+abs(k)*m for k in choices[i])
                              for i,v,m in zip(np.flatnonzero(test),q,slack,strict=True)]))
        print('refit',tag,'A scale %.8f denominator floor %.8f upper %.10f'%
              (norm(A),lower,2*STEP*limits[-1]))
    print('later upper B-P-R+S %.10f'%(2*STEP*np.mean(limits)))

    # An attainable, outcome-selected example. Refit all slopes and intercepts.
    new = y-predict(tags,names,witness,y,False)
    k = np.array(greedy)[:,None]
    for panel in [EARLY,LATE]:
        def mean(v):
            return np.mean([np.mean(v[tags==t],axis=0) for t in panel],axis=0)
        gain = mean(new**2-(new-STEP*k)**2)
        changed = sum(v!=e.x and e.tag in panel for v,e in zip(greedy,trials))
        print('selected',panel[0],'changed',changed,'real %.8f%% B-P %.10f B-P-R+S %.10f'%
              (100*gain[0]/mean(new[:,0]**2),gain[0]-gain[2],gain@contrast))


def main(root,rows=False):
    starts,names,trials = schedule(root)
    tags = np.array([e.tag for e in trials])
    x = np.array([e.x for e in trials])
    free = np.array([e.free for e in trials])
    credit = np.array([e.credit for e in trials])
    agrees = np.array([e.agrees for e in trials])
    variants = measure(trials,starts,root)
    results = {}
    print('order B P0 P R S')
    for s,(features,outcomes) in variants.items():
        y = np.array(outcomes)
        pred = predict(tags,names,np.array(features),y,s==0)
        results[s] = y-pred
        if s==0:
            persistence = y
            if rows:
                for i,e in enumerate(trials):
                    print('row',e.tag,e.a.i,e.b.i,e.d,e.h,x[i],int(e.free),int(e.credit),
                          int(e.agrees),*['%.14g'%v for v in [*y[i],*pred[i]]])
    passed = []
    for panel in [EARLY,LATE]:
        print('panel',*panel)
        all_cases = np.ones(len(tags),dtype=bool)
        r = results[0]
        real = scores('ridge',panel,tags,x,r,all_cases,free,True)
        basic = scores('persistence',panel,tags,x,persistence,all_cases,free,True)
        passed.append(bool(real and basic and all(real) and basic[1]))
        mask = np.isin(tags,panel)
        print('occupancy',Counter((int(e.free),int(e.h==e.d),e.x) for e in trials if e.tag in panel))
        for sign in (-1,1):
            fail = mask&(x==sign)
            j = np.argmin(np.where(fail,sign*r[:,0],np.inf))
            observed = persistence[j,0]
            print('miss',tags[j],trials[j].b.i,sign,'observed / baseline / cue',
                  *['%.9f'%v for v in (observed,observed-r[j,0],observed-r[j,0]+STEP*sign)])
        for label,subset in [('nonzero',x!=0),('credit',credit),('agrees',agrees)]:
            scores(label,panel,tags,x,r,subset,free)
        for s in (-1,1):
            scores('shift '+str(s),panel,tags,x,results[s],all_cases,free)
        drop = '061b' if panel==EARLY else '134a'
        scores('omit '+drop,panel,tags,x,r,tags!=drop,free)
    print('passes',all(passed))
    print('after-score gap checks')
    refit_check(root,trials,tags,names,np.array(variants[0][0]),persistence,results[0])


if __name__=='__main__':
    if len(sys.argv) not in (2,3) or (len(sys.argv)==3 and sys.argv[2]!='--rows'):
        raise SystemExit('scheduled_copy.py DATA [--rows]')
    main(Path(sys.argv[1]),len(sys.argv)==3)
