"""Reconstruct the six-row check and recount rank decisions from the input files."""
from collections import defaultdict, namedtuple
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean
import sys

import xlrd


Item = namedtuple('Item', 'rec index start role gaps')
limit = 2_000_000


def nano(x):
    return round(Decimal(str(x))*10**9)


def collect(file, src):
    files = defaultdict(list)
    for record in Path('experiments/inputs.sha256').read_text().splitlines():
        digest, name = record.split()
        if src == 'S01':
            if name != 'S01/sperm-whale-dialogues.csv':
                continue
            path = file
        else:
            if not name.startswith('S04/') or not name.endswith('.xls'):
                continue
            path = file / Path(name).name
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError('Input mismatch')
        if src == 'S01':
            with path.open(encoding='utf-8-sig') as f:
                it = csv.reader(f)
                keys = next(it)
                for line, cells in enumerate(it, 2):
                    values = tuple(nano(cells[keys.index('ICI'+str(j))])
                                   for j in range(1,int(cells[1])))
                    files[cells[0]].append(Item(cells[0],line,nano(cells[keys.index('TsTo')]),
                                                cells[keys.index('Whale')],values))
        else:
            sheet = xlrd.open_workbook(file_contents=path.read_bytes()).sheets()[0]
            for line in range(1, sheet.nrows):
                marks = [nano(c.value) for c in sheet.row(line)[4:] if c.value != '']
                if len(marks) >= 2:
                    gaps = tuple(marks[i+1]-marks[i] for i in range(len(marks)-1))
                    role = str(sheet.cell_value(line, 1))
                    files[path.stem].append(Item(path.stem,line+1,marks[0],role,gaps))
    buckets = defaultdict(list)
    for rows in files.values():
        for v in rows:
            buckets[v.rec[:5],len(v.gaps)].append(v)
    removed = set()
    for cells in buckets.values():
        for a,b in combinations(cells,2):
            if a.rec[5] != b.rec[5] and max([0]+[abs(x-y) for x,y in zip(a.gaps,b.gaps)]) <= limit:
                removed.update((a,b))
    for key in sorted(files):
        seq = []
        for row in sorted(files[key], key=lambda v:v.start):
            if row in removed:
                yield seq
                seq = []
            else:
                seq.append(row)
        yield seq


def valid(x):
    return bool(x and x.gaps and x.role and min(x.gaps)>0)


def rank(x,y):
    g = x-y
    if abs(g) <= limit:
        return 0
    return 1 if g>0 else -1


def history(item, rows, time):
    x = [sum(k.gaps) for k in rows if valid(k) and k.role == item.role
         and len(k.gaps) == len(item.gaps) and k.start + sum(k.gaps) <= time]
    return x


def center(values):
    x = sorted(values)
    return (x[len(x)//2]+x[(len(x)-1)//2])/2


for src, file in zip(('S01','S04'),sys.argv[1:]):
    counts = defaultdict(list)
    for block in collect(Path(file), src):
        for stop in range(6, len(block)+1, 6):
            x,y = block[stop-6:stop-4]
            if not valid(x) or not valid(y) or x.role==y.role or len(x.gaps)!=len(y.gaps):
                continue
            t = max(v.start+sum(v.gaps) for v in (x,y))
            forecast = rank(sum(x.gaps),sum(y.gaps))
            if forecast==0 or block[stop-4].start <= t:
                continue
            first = {v.role:v for v in reversed(block[stop-4:stop])}
            u,v = first.get(x.role), first.get(y.role)
            if not valid(u) or not valid(v):
                continue
            changed = int(any(len(i.gaps)!=len(x.gaps) for i in (u,v)))
            outcome = rank(sum(u.gaps),sum(v.gaps))
            a,b = (history(i,block[:stop-6],x.start) for i in (x,y))
            mid = last = None
            if a and b:
                mid, last = rank(center(a),center(b)),rank(a[-1],b[-1])
                counts[x.rec[:5]].append([(1+w*outcome)/2 for w in [forecast,mid,last]])
            print('case',src,x.rec,x.index,y.index,u.index,v.index,forecast,outcome,mid,last,changed)
    dates = []
    for d in sorted(counts):
        items = counts[d]
        dates.append(list(map(mean,zip(*items))))
        print('day',src,'matched',d,len(items),*map(sum,zip(*items)))
    print('summary',src,'matched',len(dates),sum(map(len,counts.values())),*map(mean,zip(*dates)))
