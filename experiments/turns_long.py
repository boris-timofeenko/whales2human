"""T01. Long starts and the end of the next three marked fives. Python 3.11+."""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import accumulate, pairwise
import json
from pathlib import Path
from runpy import run_path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
on = SimpleNamespace(**run_path(str(HERE/'turns_onset.py')))
tm = on.tm
S = tm.SEC
T = S//10
CASE = 'sw090a004_29065'


def original(root):
    hashes = {Path(key).name: h for h,key in map(str.split,(HERE/'inputs.sha256').read_text().splitlines())
              if key.startswith('S01/')}
    name = 'DominicaCodas.csv'
    archive = tm.read(root/name, hashes[name])
    print('historical coverage', len(archive), 'maximum', max(int(x['nClicks']) for x in archive))
    name = 'sperm-whale-dialogues.csv'
    rows = dict(enumerate(tm.read(root/name, hashes[name]),2))
    rec = defaultdict(list)
    by_tag = defaultdict(list)
    for i,r in rows.items():
        rec[r['REC']].append((tm.ticks(r['TsTo']),int(r['nClicks']),i))
    for k,v in rec.items():
        v.sort()
        for i in range(len(v)-3):
            by_tag[k[:6]].append(v[i:i+4])
    for n in (19,None):
        found = [h[0][2] for group in by_tag.values() for h in group
                 if (h[0][1]==n if n else 15<=h[0][1]<=25) and [x[1] for x in h[1:]]==[5]*3]
        print('S01',n or '15-25',len(found),found)
    return rows,by_tag


def matched(h, counts, source):
    return [v[0][2] for v in source[h[0].tag] if all(
        abs(x.t-t)<=tm.MS and counts[x.row]==n for x,(t,n,_) in zip(h,v,strict=True))]


def prepare_pressure(root, needed):
    p = {}
    manifest = HERE/'galapagos-ocean/extensions/tags.sha256'
    for digest,name in map(str.split,manifest.read_text().splitlines()):
        tag = 'sw'+name[5:9]
        if tag in needed:
            v = on.mat.mat_vectors(on.mat.verified(root/name,digest), (b'p',b'fs'))
            hz, = v['fs']
            if hz not in (10,12.5):
                raise ValueError(name)
            p[tag] = (v['p'],int(2*hz))
    if p.keys()!=needed:
        raise ValueError(needed-p.keys())
    return p


def movement(p, tag, end):
    raw, double_hz = p[tag]
    i = end//T
    if i+200 >= 10*(on.mat.FLAGS.get(tag,10**8)-30):
        return None
    def z(k):
        return on.median(raw[j*double_hz//20] for j in range(k-4,k+1))
    first,last = (i-204)*double_hz//20,(i+200)*double_hz//20
    if first<1 or last>=len(raw) or not all(map(on.isfinite,raw[first:last+1])):
        return None
    after = [z(i+t)-z(i) for t in range(0,201,10)]
    prior = z(i)-z(i-50)
    return dict(depth=z(i), prior=prior, before=z(i)-z(i-200), level=abs(prior)<=1,
                delta=after[-1], steps=after, hit=after[-1]>=3 and abs(prior)<=1)


def code(h):
    roles = list(dict.fromkeys(x.role for x in h))
    return ''.join('ABCD'[roles.index(x.role)] for x in h)


def main(root, details):
    tags = tm.load(root/'retagged.csv')
    raw = dict(enumerate(tm.read(root/'retagged.csv',tm.RAW),2))
    counts = {i:int(x['nClicks']) for i,x in raw.items()}
    idx = {x.row:x for seq in tags.values() for x in seq}
    s01,source = original(root)
    times = []
    for r in (s01[902],s01[903]):
        times.extend(accumulate((tm.ticks(r[f'ICI{j}']) for j in range(1,int(r['nClicks']))),
                                initial=tm.ticks(r['TsTo'])))
    print('split max us',max(abs(a-b) for a,b in zip(times,accumulate(idx[892].gaps,
          initial=idx[892].t),strict=True))/1000)
    for i in range(2174,2178):
        a,b = idx[i],idx[i+287]
        print('two views',i,b.row,'offset s',(a.t-b.t)/S,'max gap diff ms',
              max(abs(x-y) for x,y in zip(a.gaps,b.gaps,strict=True))/tm.MS)
    primary = {min((k for k in tags if tags[k][0].day==day),key=lambda k:(-len(tags[k]),k))
               for day in {v[0].day for v in tags.values()}}
    links = {tol:tm.links(tags,tol) for tol in (2,1)}
    groups = defaultdict(list)
    longs = {i for i,n in counts.items() if 15<=n<=25}
    for x in idx.values():
        groups[x.tag,x.rec].append(x)
    needed = primary | {idx[i].tag for i in longs}
    for marks in groups.values():
        marks.sort(key=lambda x:(x.t,x.row))
        for j,x in enumerate(marks):
            if x.row in longs:
                for m in marks[j:j+4]:
                    for link in links.values():
                        needed.update(y.tag for y in link[m.row])
    p = prepare_pressure(root,needed)
    print('sensors',len(p),sorted(p))

    def end(x):
        return x.end if x.gaps else x.t+tm.ticks(raw[x.row]['Duration'])

    @lru_cache(None)
    def motion(i):
        x = idx[i]
        return movement(p,x.tag,end(x))

    def peers(x):
        return {str(tol):dict(row=v[0].row, motion=motion(v[0].row)) if len(v)==1 else None
                for tol,link in links.items() for v in [link.get(x.row,[])]}

    result,windows = [],[]
    for (tag,rec),seq in groups.items():
        if tag not in needed:
            continue
        ties = Counter(x.t for x in seq)
        fives = [m for m in seq if counts[m.row]==5 and len(m.gaps)==4 and
                 m.exclude!='intervals' and ties[m.t]==1 and motion(m.row)]
        for j,x in enumerate(seq):
            i = x.row
            if i not in longs and not (tag in primary and counts[i]==5):
                continue
            h = seq[j:j+4]
            sizes = [counts[v.row] for v in h]
            ready = len(h)==4 and all(ties[v.t]==1 for v in h) and all(
                b.t-a.t<=10*S for a,b in pairwise(h))
            literal = sizes[1:]==[5,5,5]
            complete = ready and literal and all(end(v)<=end(h[-1]) for v in h)
            if tag in primary and ready:
                windows.append(dict(row=i,rows=[m.row for m in h],end=end(h[-1]),day=x.day,rec=rec,long=i in longs,tail=literal,
                                    complete=complete,motion=motion(h[-1].row) if complete else None))
            if i not in longs:
                continue
            z = motion(i)
            pool = [v for v in fives if z and abs(end(v)-end(x))>=40*S and
                    motion(v.row)['level']==z['level'] and abs(motion(v.row)['depth']-z['depth'])<=10]
            ctrl = min(pool,key=lambda v:(abs(end(v)-end(x)),v.row),default=None)
            last = h[-1]
            result.append(dict(row=i,day=x.day,tag=tag,rec=rec,primary=tag in primary,code=code(h),
                tail_ms=[[g/tm.MS for g in m.gaps] for m in h[1:]] if literal else [],
                rows=[m.row for m in h],counts=sizes,ready=ready,literal=literal,complete=complete,
                fallback=not x.gaps,credit_missing=any(not raw[m.row]['Focal'] for m in h),
                ms=[g/tm.MS for g in x.gaps],duration=(end(x)-x.t)/S,
                pauses=[(b.t-end(a))/S for a,b in pairwise(h)],
                delay=(end(last)-end(x))/S if literal else None,
                interrupted=[v.row for v in seq if last.t<v.t<end(last)] if literal else [],
                s01=matched(h,counts,source) if literal else [],motion=z,peers=peers(x),
                final=motion(last.row) if literal else None,final_peers=peers(last) if literal else {},
                control=dict(row=ctrl.row,motion=motion(ctrl.row)) if ctrl else None))
    result.sort(key=lambda x:(x['day'],x['tag'],x['row']))
    # Post hoc, after the unmatched comparison.
    eligible = [w for w in windows if w['motion'] and w['motion']['level']]
    for w in eligible:
        if w['long']:
            others=[v for v in eligible if not v['long'] and v['rec']==w['rec'] and
                    abs(v['end']-w['end'])>=40*S and abs(v['motion']['depth']-w['motion']['depth'])<=1]
            v=min(others,key=lambda v:(abs(v['end']-w['end']),v['row']),default=None)
            w['matched']=v['row'] if v else None
            print('post hoc',w['row'],round(w['motion']['delta'],3),w['matched'],
                  round(v['motion']['delta'],3) if v else None)
    for long in (True,False):
        seen=set()
        groups=0
        for w in sorted((x for x in eligible if x['long']==long),key=lambda x:(x['rec'],x['end'])):
            if not seen.intersection(w['rows']):
                groups+=1
            seen.update(w['rows'])
        print('shared-row groups',long,groups)
    for x in result:
        if x['motion'] and idx[x['row']].motion:
            m=idx[x['row']]
            z=movement(p,m.tag,m.t)
            if not z or abs(z['depth']-m.motion[0])>0.0000051:
                raise ValueError(f'Check sensor clock at {m.row}')
    summary(result,windows)
    if details:
        print('local',json.dumps(dict(events=result,windows=windows),allow_nan=False,separators=(',',':')))


def outcomes(rows):
    v=[x for x in rows if x]
    return (len(v),sum(x['delta']>=3 for x in v),sum(x['delta']<=-3 for x in v),
            sum(x['before']>=3 for x in v),sum(x['level'] for x in v),sum(x['hit'] for x in v))


def summary(events,windows):
    print('motion columns: measured, down, up, prior down, level, level then down')
    for label,seq in [('all',events),('primary',[x for x in events if x['primary']]),
                      ('other dates',[x for x in events if x['primary'] and x['day']!='2015-03-31'])]:
        print(label,len(seq),'19',sum(x['counts'][0]==19 for x in seq),
              'literal, ready, completed',sum(x['literal'] for x in seq),
              sum(x['literal'] and x['ready'] for x in seq),sum(x['complete'] for x in seq))
        print('next',Counter(x['counts'][1] if len(x['counts'])>1 else None for x in seq))
        print('long',outcomes([x['motion'] for x in seq]),'valid gaps',
              outcomes([x['motion'] for x in seq if not x['fallback']]))
        print('after three',outcomes([x['final'] for x in seq if x['complete']]))
        paired = [x for x in seq if x['control']]
        print('matched long',outcomes([x['motion'] for x in paired]),'five',
              outcomes([x['control']['motion'] for x in paired]),'unique controls',
              len({x['control']['row'] for x in paired}))
    # Post hoc sensitivity to ongoing dives and different starting depth.
    early = [x for x in events if x['primary'] and x['motion'] and x['motion']['hit']]
    print('earlier 20 s already down', [x['row'] for x in early if x['motion']['before']>=3])
    print('other immediate hits', [x['row'] for x in early if x['motion']['before']<3])
    for long in (True,False):
        subset=[w['motion'] for w in windows if w['long']==long and w['motion'] and
                w['motion']['level'] and w['motion']['depth']<=10 and w['motion']['before']<3]
        print('post hoc shallow, preceding <3, long',long, outcomes(subset))
    for day in sorted({x['day'] for x in events}):
        rows=[x for x in events if x['day']==day]
        print(day,len(rows),outcomes([x['motion'] for x in rows]),
              'primary',outcomes([x['motion'] for x in rows if x['primary']]))
    both = {x['rec'] for x in windows if x['long']} & {x['rec'] for x in windows if not x['long']}
    for label,v in [('all',windows),('common',[x for x in windows if x['rec'] in both]),
                    ('excluding case REC',[x for x in windows if x['rec']!=CASE]),
                    ('other dates',[x for x in windows if x['day']!='2015-03-31'])]:
        for long in (True,False):
            rows=[x for x in v if x['long']==long]
            print(label,'long' if long else 'five',len(rows),'next 555',sum(x['tail'] for x in rows),
                  'complete',sum(x['complete'] for x in rows),outcomes([x['motion'] for x in rows]))
    for x in events:
        if x['literal']:
            print(x['row'],x['counts'][0],x['code'],x['complete'],x['s01'],
                  *[round(v['delta'],3) if v else None for v in [x['motion'],x['final']]],
                  'paired ends',[(k,v['row']) for k,v in x['final_peers'].items() if v])


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('--details',action='store_true')
    args=cli.parse_args()
    main(args.root,args.details)
