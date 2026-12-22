"""T-1393. Independent integer-time audit using distinct marks and interval sets."""
from decimal import Decimal
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import sys

NS = 10**9
F = dict(a=614,b=628,c=633)
M = dict(a=613,b=628,c=634)


def streams(path):
    if sha256(path.read_bytes()).hexdigest() != '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2':
        raise ValueError('Expected clall.txt revision f35af43')
    marks = {k:set() for k in F}
    tags = {'"sw02_254'+k+'"':k for k in F}
    with path.open() as f:
        next(f)
        for line in f:
            _,t,tag,_ = line.split()
            if tag in tags:
                s = Decimal(t)
                if s.is_finite() and s>=0:
                    marks[tags[tag]].add(round(s*NS))
    return {k:sorted(v) for k,v in marks.items()}


def select(seq):
    run = 0
    for x,y in zip(seq,seq[1:]):
        gap = y-x
        if run>=4 and gap>2*NS:
            yield x
        run = run+1 if NS//5<=gap<=3*NS//2 else 0


def count(a,b,mode,marks,candidates):
    shift = {'early':-30,'late':30}.get(mode,0)
    offsets = [(60*(s[b]-s[a])+shift)*NS for s in (F,M)]
    start = marks[b][0]+max(offsets)
    end = marks[b][-1]+min(offsets)-90*NS
    windows = set()
    for x in candidates[a]:
        if start<=x<=end:
            if mode=='outside' and any((736-s[a])*60*NS-90*NS<=x<=(860-s[a])*60*NS
                                        for s in (F,M)):
                continue
            windows.add(x)
    def hits(offset):
        return {x for t in candidates[b] for x in windows if t+offset-90*NS<=x<t+offset}
    field, article = map(hits,offsets)
    print('pair',mode,a,b,len(candidates[a]),len(windows),len(field & article),
          len(field-article),len(article-field),len(windows-field-article))


if __name__=='__main__':
    raw = streams(Path(sys.argv[1]))
    events = {k:list(select(v)) for k,v in raw.items()}
    for mode in ('base','early','late','outside'):
        for a,b in permutations('abc',2):
            count(a,b,mode,raw,events)
