"""Recount on decimal timestamps, independent REC windows and second MAT reader."""
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import pairwise
from pathlib import Path
from runpy import run_path
import json
import sys

HERE = Path(__file__).resolve().parent
old = run_path(str(HERE/'turns_motion_check.py'))
read_sensor = run_path(str(HERE/'surface_chorus_check.py'))['load_sensor']


def verify_depth(record, i, raw, data):
    x=raw[i]
    samples,hz=data[x['Tag']]
    base=int(x['end']*10)
    if base-204<1 or (base+200)*hz/10>=len(samples):
        assert record is None
        return
    def depth(j):
        return sorted(samples[int(hz*k/10)] for k in range(j-4,j+1))[2]
    z=depth(base)
    steps=[depth(base+10*s)-z for s in range(21)]
    assert z==record['depth'] and steps==record['steps'] and record['delta']==steps[-1]
    assert record['prior']==z-depth(base-50) and record['before']==z-depth(base-200)
    assert record['level']==(abs(z-depth(base-50))<=1)
    assert record['hit']==(record['level'] and steps[-1]>=3)


def main(root, path):
    if not __debug__:
        raise RuntimeError('Assertions required')
    d, = [json.loads(line[6:]) for line in path.read_text().splitlines() if line.startswith('local ')]
    raw, rec, counts=old['corpus'](root/'retagged.csv')
    links={str(k):old['align'](raw,counts,D(k)/1000) for k in (1,2)}
    for r in raw.values():
        if not r['valid']:
            r['end']=r['t']+D(r['Duration'])
    freq=Counter(r['Tag'] for r in raw.values())
    take={}
    for x in sorted(raw.values(),key=lambda x:(-freq[x['Tag']],x['Tag'])):
        take.setdefault(x['day'],x['Tag'])
    events={x['row']:x for x in d['events']}
    windows={x['row']:x for x in d['windows']}
    assert len(events)==len(d['events']) and len(windows)==len(d['windows'])
    assert set(events)=={i for i,x in raw.items() if 15<=x['n']<=25}
    wanted={raw[i]['Tag'] for i in events}|set(take.values())
    for x in events.values():
        for k in ('peers','final_peers'):
            wanted.update(raw[v['row']]['Tag'] for v in x[k].values() if v)
    data={}
    for line in (HERE/'galapagos-ocean/extensions/tags.sha256').read_text().splitlines():
        digest,name=line.split()
        tag='sw'+name[5:9]
        if tag in wanted:
            hz,p,_,_=read_sensor(root/name,digest,tag)
            data[tag]=p,hz
    expected=set()
    for (tag,segment),ids in rec.items():
        times=Counter(raw[i]['t'] for i in ids)
        for pos,i in enumerate(ids):
            r=raw[i]
            if i not in events and r['n']!=5:
                continue
            group=ids[pos:pos+4]
            marks=[raw[j] for j in group]
            sizes=[x['n'] for x in marks]
            primary=tag==take[r['day']]
            ok=(len(group)==4 and all(times[x['t']]==1 for x in marks) and
                all(0<b['t']-a['t']<=10 for a,b in pairwise(marks)))
            tail=sizes[1:]==[5,5,5]
            complete=ok and tail and marks[-1]['end']==max(x['end'] for x in marks)
            if primary and ok:
                expected.add(i)
                w=windows[i]
                assert (w['tail'],w['long'],w['complete'])==(tail,i in events,complete)
                if complete:
                    verify_depth(w['motion'],group[-1],raw,data)
            if i not in events:
                continue
            e=events[i]
            assert e['rows']==group and e['counts']==sizes and e['primary']==primary
            assert e['literal']==tail and e['complete']==complete and e['ready']==ok
            assert e['fallback']==(not r['valid'])
            verify_depth(e['motion'],i,raw,data)
            if tail:
                verify_depth(e['final'],group[-1],raw,data)
            for key,mark in [('peers',i)]+([('final_peers',group[-1])] if tail else []):
                for tol,match in links.items():
                    other=match[mark]
                    v=e[key][tol]
                    assert (v is not None)==(len(other)==1)
                    if v:
                        assert v['row']==other[0]
                        verify_depth(v['motion'],other[0],raw,data)
            if e['motion']:
                options=[]
                for j in ids:
                    q=raw[j]
                    if (q['n']!=5 or not q['valid'] or times[q['t']]!=1 or
                            abs(q['length']-D(q['Duration']))>D('.0001') or abs(q['end']-r['end'])<40):
                        continue
                    p,hz=data[tag]
                    start=int(q['end']*10)
                    if start-204<1 or (start+200)*hz/10>=len(p):
                        continue
                    z,z5=[sorted(p[int(hz*k/10)] for k in range(t-4,t+1))[2]
                          for t in (start,start-50)]
                    if (abs(z-z5)<=1)==e['motion']['level'] and abs(z-e['motion']['depth'])<=10:
                        options.append((abs(q['end']-r['end']),j))
                assert (e['control']['row'] if e['control'] else None)==(min(options)[1] if options else None)
                if options:
                    verify_depth(e['control']['motion'],min(options)[1],raw,data)
    assert set(windows)==expected
    for i,w in windows.items():
        if not (w['long'] and w['motion'] and w['motion']['level']):
            continue
        def last(j):
            group=rec[raw[j]['Tag'],raw[j]['REC']]
            return raw[group[group.index(j)+3]]['end']
        candidates=[]
        for j,q in windows.items():
            if q['long'] or not q['motion'] or not q['motion']['level'] or w['rec']!=q['rec']:
                continue
            distance=abs(last(i)-last(j))
            if distance>=40 and abs(w['motion']['depth']-q['motion']['depth'])<=1:
                candidates.append((distance,j))
        assert w['matched']==(min(candidates)[1] if candidates else None)
    v=defaultdict(list)
    for i,x in enumerate(old['read'](root/'sperm-whale-dialogues.csv'),2):
        v[x['REC']].append((D(x['TsTo']),int(x['nClicks']),i))
    exact=[]
    for group in v.values():
        group.sort()
        for a,b,c,f in zip(group,group[1:],group[2:],group[3:]):
            if (a[1],b[1],c[1],f[1])==(19,5,5,5):
                exact.append(a[2])
    assert sorted(exact)==[2208,2496]
    for e in events.values():
        if e['literal']:
            ids=[]
            for name,group in v.items():
                if name[:6]!=e['tag']:
                    continue
                for pos in range(len(group)-3):
                    if all(n==raw[i]['n'] and abs(t-raw[i]['t'])<=D('.001')
                           for (t,n,_),i in zip(group[pos:pos+4],e['rows'])):
                        ids.append(group[pos][2])
            assert ids==e['s01']
    print('verified',len(events),'long marks,',len(windows),'primary histories, exact S19A',
          [i for i,x in events.items() if x['counts']==[19,5,5,5]],'S01',sorted(exact))


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
