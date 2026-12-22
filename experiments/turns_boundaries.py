"""Exploratory T01. Pauses between catalogued arrivals. Python 3.11+."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from itertools import accumulate, pairwise
from math import exp, log, log1p
from pathlib import Path
from runpy import run_path
from statistics import mean, median
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
tl = SimpleNamespace(**run_path(str(HERE/'turns_long.py')))
tm = tl.tm
MS, S = tm.MS, tm.SEC
S01 = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'


@dataclass(frozen=True, order=True)
class Click:
    tag: str
    time: int
    row: int
    pos: int
    rec: str
    role: str
    size: int


def restore(rows):
    groups, barriers = defaultdict(list), defaultdict(list)
    bad = []
    for i, r in enumerate(rows, 2):
        rec, role = r['REC'], r['Whale']
        tag = r.get('Tag', rec[:6])
        key = tag, rec, role
        start, dur = tm.ticks(r['TsTo']), tm.ticks(r['Duration'])
        n = int(r['nClicks'])
        gaps = [tm.ticks(r.get(f'ICI{j}')) for j in range(1, n)]
        if n < 1 or any(g <= 0 for g in gaps) or abs(sum(gaps)-dur) > MS//10:
            barriers[key].append((start, start+max(dur, sum(map(abs, gaps)))))
            bad.append(i)
            continue
        times = list(accumulate(gaps, initial=start))
        groups[key].append([Click(tag, t, i, j, rec, role, n) for j,t in enumerate(times,1)])
    chains, reasons = [], Counter()
    for key, marks in groups.items():
        marks.sort()
        busy = set()
        for i, mark in enumerate(marks):
            for other in marks[i+1:]:
                if other[0].time > mark[-1].time:
                    break
                busy.update((mark[0].row, other[0].row))
        seq = sorted(c for mark in marks for c in mark)
        chains.append([seq[0]])
        for a,b in pairwise(seq):
            if a.row in busy or b.row in busy:
                why = 'overlap'
            elif b.time-a.time < 2*MS:
                why = 'tiny'
            elif any(x <= b.time and y >= a.time for x,y in barriers[key]):
                why = 'invalid'
            else:
                chains[-1].append(b)
                continue
            reasons[why] += 1
            chains.append([b])
    print('rows',len(rows),'excluded',bad,'clicks',sum(map(len,chains)),
          'chains',len(chains),'blocked edges',dict(reasons))
    return chains


def edges(chains):
    for seq in chains:
        gaps = [b.time-a.time for a,b in pairwise(seq)]
        for i,(a,b) in enumerate(pairwise(seq)):
            context = gaps[i-3:i]+gaps[i+1:i+4] if 3 <= i < len(gaps)-3 else []
            local = bool(context and gaps[i] >= 300*MS and gaps[i] > 2*median(context))
            yield a,b,gaps[i]/MS,local


# Nearest grid point in natural log milliseconds, then discrete Gaussian smoothing.
GRID = [exp(i*.02) for i in range(462)]


def densities(data, primary, dates, width):
    hist = defaultdict(Counter)
    for a,b,g,_ in data:
        if a.tag in primary and g <= 10000:
            hist[dates[a.tag]][round(log(g)/.02)] += 1
    kernel = [exp(-.5*(i*.02/width)**2) for i in range(len(GRID))]
    return {d:[sum(n*kernel[abs(j-i)] for i,n in h.items())/h.total()
               for j in range(len(GRID))] for d,h in hist.items()}


def cut(curves, days):
    y = [sum(col) for col in zip(*(curves[d] for d in sorted(days)),strict=True)]
    peaks = [i for i in range(1,len(y)-1) if y[i-1] < y[i] > y[i+1]]
    modes = [max((i for i in peaks if lo <= GRID[i] <= hi),key=y.__getitem__,default=None)
             for lo,hi in [(80,400),(800,8000)]]
    if None in modes:
        return None
    left,right = modes
    low = min(range(left+1,right),key=y.__getitem__)
    return GRID[low]


def decisions(g, local, threshold):
    return {'gap':g >= threshold, 'local':local or g >= threshold,
            '500':g >= 500, '1000':g >= 1000}


def audit(data, primary, dates, name):
    models = {w:densities(data,primary,dates,w) for w in (.12,.18,.24)}
    days = set(models[.18])
    byday = {d:[cut(model,days-{d}) for model in models.values()] for d in sorted(days)}
    for d,cs in byday.items():
        print(name,d,*(round(c,3) if c else '-' for c in cs))
    cuts = {d:c for d,(_,c,_) in byday.items() if c}
    scores = defaultdict(Counter)
    long_edges = defaultdict(list)
    eligible = 0
    for a,b,g,local in data:
        d = dates[a.tag]
        if a.tag not in primary or d not in cuts:
            continue
        eligible += 1
        for rule,split in decisions(g,local,cuts[d]).items():
            scores[rule][split,a.row!=b.row] += 1
        if a.row==b.row and 15 <= a.size <= 25:
            long_edges[a.row].append((a,g,local))
    for rule,v in scores.items():
        tp,fp,fn = v[True,True],v[True,False],v[False,True]
        print(name,rule,'edges TP FP FN F1',eligible,tp,fp,fn,round(2*tp/(2*tp+fp+fn),5))
    full = [v for v in long_edges.values() if len(v)==v[0][0].size-1]
    for size in (None,19):
        keep = [v for v in full if size is None or v[0][0].size==size]
        print(name,size or 'long',len(keep),'split rows by rule',
              {k:[v[0][0].row for v in keep if any(
                  decisions(g,l,cuts[dates[a.tag]])[k] for a,g,l in v)]
               for k in decisions(0,False,1)})
    for d in sorted(cuts):
        near = [(abs(g-569),a,g,l) for v in full for a,g,l in v if dates[a.tag]==d]
        if near:
            _,a,g,l = min(near)
            print(name,'nearest',d,a.row,a.size,a.pos,round(g,4),l)
    return cuts,models[.18]


def link(left,right):
    def index(chains):
        out = defaultdict(list)
        for seq in chains:
            if seq[0].tag != 'sw133a':
                out[seq[0].tag].extend(seq)
        for seq in out.values():
            seq.sort()
        return out
    def one(a,b):
        result = {}
        for tag in a.keys() & b.keys():
            times = [c.time for c in b[tag]]
            for c in a[tag]:
                lo = bisect_left(times,c.time-MS//10)
                if bisect_right(times,c.time+MS//10)==lo+1:
                    result[c] = b[tag][lo]
        return result
    a,b = index(left),index(right)
    ab,ba = one(a,b),one(b,a)
    return {x:y for x,y in ab.items() if ba.get(y)==x}


def compare(data,other,pairs,primary,cuts,dates):
    targets = {(a,b) for a,b,_,_ in other}
    totals = Counter()
    for a,b,g,l in data:
        x,y = pairs.get(a),pairs.get(b)
        if a.tag not in primary or (x,y) not in targets:
            continue
        t = cuts.get(dates[a.tag])
        totals[a.row!=b.row,x.row!=y.row] += 1
        if (a.row!=b.row)!=(x.row!=y.row):
            print('dispute',a.tag,a.row,a.pos,b.row,x.row,y.row,round(g,4),
                  decisions(g,l,t) if t else '-')
    print('linked',len(pairs),'primary edges',totals.total(),dict(totals))


def forecast(root,chains,pairs,primary,dates,curves):
    # Post-hoc context for the displayed fragments. End of the selected
    # row, regardless of split. sw090b is a second view, outside the fit.
    wanted = {892,1650,2174,2461,1340,1347,1753,293,1065,1067}
    ends = [c for seq in chains for c in seq if c.row in wanted and c.pos==c.size]
    chosen = {}
    for c in sorted(pairs):
        if c.tag in primary:
            chosen.setdefault((c.tag,c.time//(30*S)),c)
    p = tl.prepare_pressure(root,{c.tag for c in chosen.values()} | {c.tag for c in ends})
    for c in sorted(ends):
        m = tl.movement(p,c.tag,c.time)
        print('depth',c.row,*([round(m[k],5) for k in ('depth','prior','delta')] if m else ['NA']))
    panel = {c:m for c in chosen.values() if (m:=tl.movement(p,c.tag,c.time))}
    days = {dates[c.tag] for c in panel}
    print('landmarks',len(chosen),len(panel),'dates',len(days))
    losses = []
    different = Counter()
    for d in sorted(days):
        t = cut(curves,days-{d})
        if t is None:
            print('no cut',d)
            continue
        runs = {}
        for seq in chains:
            n = 1
            runs[seq[0]] = n
            for a,b in pairwise(seq):
                n = 1 if b.time-a.time >= t*MS else n+1
                runs[b] = n
        train = [c for c in panel if dates[c.tag]!=d]
        test = [c for c in panel if dates[c.tag]==d]
        for c in test:
            different['S19A vs S01'] += c.pos != pairs[c].pos
            different['S19A vs gap'] += c.pos != runs[c]
            different['S01 vs gap'] += pairs[c].pos != runs[c]
        loss = []
        for j in range(4):
            def features(c):
                m = panel[c]
                v = [m['depth'],m['prior'],m['before']]
                if j:
                    v.append(log1p((c.pos,pairs[c].pos,runs[c])[j-1]))
                return v
            pred = tm.predict(list(map(features,train)),[panel[c]['delta'] for c in train],
                              list(map(features,test)))
            loss.append(mean(abs(y-panel[c]['delta']) for y,c in zip(pred,test,strict=True)))
        losses.append(loss)
        print('MAE',d,len(test),round(t,3),*(round(v,6) for v in loss))
    if losses:
        print('test disagreements',dict(different))
        print('daily mean base S19A S01 gap',*(round(mean(x),7) for x in zip(*losses)))
        print('gap wins',*[sum(row[-1]<row[j] for row in losses) for j in range(3)])


def tempo(chains, primary):
    for pre,post in ((3,3),(4,13)):
        counts = Counter()
        for seq in chains:
            if seq[0].tag not in primary:
                continue
            g = [(b.time-a.time)/MS for a,b in pairwise(seq)]
            for j in range(pre,len(g)-post):
                left,right = g[j-pre:j],g[j+1:j+1+post]
                if not 300 <= g[j] <= 2000 or max(left+right) >= 300:
                    continue
                band = 'short' if g[j]<=800 else 'long'
                ratio = median(left)/median(right)
                counts[band,'all'] += 1
                if pre==4 and band=='short':
                    print('full context',seq[j].row,g[j],median(left),median(right))
                if ratio >= 3 or ratio <= 1/3:
                    counts[band,'faster' if ratio>=3 else 'slower'] += 1
                    if band=='short' or pre==4:
                        a,b = seq[j:j+2]
                        print('shift',pre,a.tag,a.row,a.pos,b.row,b.pos,g[j],
                              median(left),median(right),round(ratio,3))
        print('tempo',pre,post,dict(counts))


def main(root, export):
    dates = {r['tag']:r['date'] for r in tm.read(tm.HERE/'deployments.csv',tm.DATES)}
    rows = tm.read(root/'retagged.csv',tm.RAW)
    counts = Counter(r['Tag'] for r in rows)
    primary = {min((t for t in counts if dates[t]==d),key=lambda t:(-counts[t],t))
               for d in {dates[t] for t in counts}}
    left = restore(rows)
    right = restore(tm.read(root/'sperm-whale-dialogues.csv',S01))
    data,other = list(edges(left)),list(edges(right))
    cuts,curves = audit(data,primary,dates,'S19A')
    alt,_ = audit(other,primary,dates,'S01')
    tempo(left,primary)
    pairs = link(left,right)
    compare(data,other,pairs,primary,cuts,dates)
    for i in (892,2174,2461):
        seq = sorted(c for s in left for c in s if c.row==i)
        g = [(b.time-a.time)/MS for a,b in pairwise(seq)]
        k = g.index(max(g))
        others = [c.row for s in left for c in s if c.tag==seq[0].tag
                  and seq[k].time<c.time<seq[k+1].time]
        matched = [pairs[c] for c in seq if c in pairs]
        print('case',i,'ms',g,'max after',k+1,'inside',others,
              'S01',dict(Counter(c.row for c in matched)),
              'max us',max(abs(c.time-pairs[c].time) for c in seq if c in pairs)/1000)
    for a,b,g,l in data:
        if a.row==895 and b.row==897:
            print('tail gap',g)
    for first,last in [(892,897),(2174,2177),(2461,2464)]:
        for rule in ('gap','local','500','1000'):
            starts = []
            for seq in left:
                runs = [[seq[0]]]
                for a,b,g,l in edges([seq]):
                    if decisions(g,l,cuts[dates[a.tag]])[rule]:
                        runs.append([])
                    runs[-1].append(b)
                for run in runs:
                    if any(first <= c.row <= last for c in run):
                        starts.append((run[0],len(run),run[-1].row))
            print('regroup',first,rule,[(a.row,a.pos,n,end) for a,n,end in sorted(starts)])
    if export:
        write(export,[(left,cuts,'S19A'),(right,alt,'S01')],primary,dates,pairs)
    forecast(root,left,pairs,primary,dates,curves)


def write(path,editions,primary,dates,pairs):
    with path.open('w',newline='') as f:
        out = csv.writer(f)
        out.writerow('edition,date,tag,primary,rec,role,time_ns,row,position,size,chain,gap_ms,cut_ms,split,context_split,linked_row,linked_pos'.split(','))
        for chains,cuts,name in editions:
            rows = []
            for j,seq in enumerate(chains,1):
                prev = {b:(g,l) for a,b,g,l in edges([seq])}
                for c in seq:
                    d = dates[c.tag]
                    t = cuts.get(d)
                    g,l = prev.get(c,('',False))
                    v = decisions(g,l,t) if t and g!='' else {}
                    x = pairs.get(c)
                    rows.append((c,[name,d,c.tag,int(c.tag in primary),c.rec,c.role,c.time,
                                    c.row,c.pos,c.size,j,g,t or '',v.get('gap',''),v.get('local',''),
                                    x.row if x else '',x.pos if x else '']))
            out.writerows(r for _,r in sorted(rows))
            pairs = {v:k for k,v in pairs.items()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--export',type=Path)
    args = parser.parse_args()
    main(args.root,args.export)
