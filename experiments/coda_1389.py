"""Local duration rank in disjoint rows of previously annotated records."""
import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import groupby
from pathlib import Path
from statistics import mean, median

import xlrd


@dataclass
class Call:
    file: str
    row: int
    start: int
    role: str
    gaps: tuple

    @property
    def duration(self):
        return sum(self.gaps)


MS = 1_000_000


def ns(x):
    return round(float(x) * 1_000_000_000)


def read(dialogue, folder):
    may = []
    for line in Path('experiments/inputs.sha256').read_text().splitlines():
        digest, name = line.split()
        if name == 'S01/sperm-whale-dialogues.csv':
            path = dialogue
        elif name.startswith('S04/') and name.endswith('.xls'):
            path = folder / Path(name).name
            may.append(path.name)
        else:
            continue
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError('Check input version ' + path.name)
        if path == dialogue:
            with path.open(encoding='utf-8-sig') as f:
                for i, r in enumerate(csv.DictReader(f), 2):
                    gaps = tuple(ns(r['ICI'+str(k)]) for k in range(1, int(r['nClicks'])))
                    yield Call(r['REC'], i, ns(r['TsTo']), r['Whale'], gaps)
        else:
            sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
            for j in range(1, sheet.nrows):
                row = sheet.row_values(j)
                t = [ns(x) for x in row[4:] if x != '']
                if len(t) >= 2:
                    g = tuple(y-x for x, y in zip(t, t[1:]))
                    yield Call(path.stem, j+1, t[0], str(row[1]), g)
    assert len(may) == 27


def segments(rows, src):
    seen, files = defaultdict(list), defaultdict(list)
    omit = set()
    for i, a in enumerate(rows):
        bucket = seen[a.file[:5], len(a.gaps)]
        for j, b in bucket:
            if a.file[:6] != b.file[:6] and all(abs(u-v) <= 2*MS for u,v in zip(a.gaps,b.gaps)):
                omit.update([i,j])
        bucket.append((i,a))
        files[a.file].append(i)
    print('rows', src, len(rows), len(files), 'blank role', sum(not r.role for r in rows),
          'disputed', len(omit))
    for name, indices in sorted(files.items()):
        indices.sort(key=lambda j: rows[j].start)
        for keep, block in groupby(indices, key=lambda j: j not in omit):
            if keep:
                yield [rows[j] for j in block]


def sign(v):
    return int(v > 2*MS) - int(v < -2*MS)


def good(a):
    return bool(a.role and a.gaps and min(a.gaps) > 0)


def end(a):
    return a.start + a.duration


def prior(a, b, before):
    h = [[v.duration for v in before if good(v) and v.role == u and end(v) <= a.start
          and len(v.gaps) == len(a.gaps)] for u in (a.role,b.role)]
    if all(h):
        return sign(median(h[0])-median(h[1])), sign(h[0][-1]-h[1][-1])
    return None, None


def selected(blocks, src):
    out, tied, donors = [], 0, []
    for block in blocks:
        j = 0
        while j+4 <= len(block):
            a,b,c,d = block[j:j+4]
            if (a.role == b.role or a.role != c.role or b.role != d.role or
                    len({len(v.gaps) for v in (a,b,c,d)}) > 1):
                j += 1
                continue
            h,k = prior(a,b,block[:j])
            j += 4
            if not all(map(good,(a,b,c,d))):
                continue
            x,y = sign(a.duration-b.duration), sign(c.duration-d.duration)
            # Original pilot allowed a tied first pair in the donor block.
            if y:
                donors.append((a.file, a.row, y))
            if x*y == 0:
                tied += 1
                continue
            key = (a.file,a.role,b.role,len(a.gaps))
            out.append((key,x,y,h,k,max(end(a),end(b)) <= c.start,
                        end(a) <= b.start and end(b) <= c.start and end(c) <= d.start))
    print('ties',src,tied)
    # Include every final-pair donor, subtract one self-comparison per block.
    old = [(x==y,x==w) for key,x,y,*_ in out for f,_,w in donors if f==key[0]]
    n = len(old)-len(out)
    print('initial-exchange',src,n,
          (sum(a for a,b in old)-sum(x==y for _,x,y,*_ in out))/n,
          (sum(b for a,b in old)-sum(x==y for _,x,y,*_ in out))/n)
    for label, rows in [('all',out),('complete',[v for v in out if v[5]]),
                        ('clear',[v for v in out if v[6]]),
                        ('without061',[v for v in out if v[0][0][:5] != 'sw061'])]:
        matched = [(x==y,h==y,k==y) for _,x,y,h,k,*_ in rows if h is not None]
        pairs, rotating = [], []
        for i, (key,x,y,*_) in enumerate(rows):
            peers = []
            for j,(other,_,w,*_) in enumerate(rows):
                if i != j and other[0] == key[0]:
                    pairs.append((x==y,x==w))
                    if key == other:
                        peers.append(x==w)
            if peers:
                rotating.append((x==y,mean(peers)))
        print('selected',src,label,len(rows),sum(x==y for _,x,y,*_ in rows),
              'matched',len(matched),*map(sum,zip(*matched)))
        for name,z in [('any',pairs),('ordered',rotating)]:
            print('exchange',src,label,name,len(z),*map(mean,zip(*z)))


def score(x,y):
    return .5 if not x or not y else float(x == y)


def forecast(blocks,src):
    counts = Counter()
    observed = defaultdict(list)
    for block in blocks:
        for j in range(0,len(block),6):
            group = block[j:j+6]
            if len(group) < 6:
                counts['partial'] += 1
                counts['tailrows'] += len(group)
                continue
            a,b,*rest = group
            if not good(a) or not good(b) or a.role == b.role or len(a.gaps) != len(b.gaps):
                counts['initial'] += 1
                continue
            x = sign(a.duration-b.duration)
            if not x or max(end(a),end(b)) >= rest[0].start:
                counts['tie_or_started'] += 1
                continue
            h,k = prior(a,b,block[:j])
            c,d = [next((r for r in rest if r.role == u),None) for u in (a.role,b.role)]
            if not (c and d and good(c) and good(d)):
                counts['unknown'] += 1
                continue
            y = sign(c.duration-d.duration)
            changed = int(any(len(r.gaps) != len(a.gaps) for r in (c,d)))
            print('case',src,a.file,a.row,b.row,c.row,d.row,x,y,h,k,changed)
            counts['scored'] += 1
            day = a.file[:5]
            observed['all',day].append([score(x,y)])
            if h is not None:
                v = [score(p,y) for p in (x,h,k)]
                observed['matched',day].append(v)
                observed['changed' if changed else 'same',day].append(v)
    print('filter',src,dict(counts))
    for sample in ('all','matched','changed','same'):
        dates = []
        for (kind,day),v in sorted(observed.items()):
            if kind == sample:
                print('day',src,sample,day,len(v),*map(sum,zip(*v)))
                dates.append([len(v),*map(mean,zip(*v))])
        print('summary',src,sample,len(dates),sum(v[0] for v in dates),
              *map(mean,zip(*(v[1:] for v in dates))))
        if sample == 'matched' and len(dates)>1:
            for k in (2,3):
                z = [v[1]-v[k] for v in dates]
                print('omit',src,k,min((sum(z)-v)/(len(z)-1) for v in z),
                      max((sum(z)-v)/(len(z)-1) for v in z))


if __name__ == '__main__':
    calls = list(read(Path(sys.argv[1]),Path(sys.argv[2])))
    for src in ('S01','S04'):
        parts = list(segments([r for r in calls if ('Coda' in r.file) == (src=='S04')],src))
        selected(parts,src)
        forecast(parts,src)
