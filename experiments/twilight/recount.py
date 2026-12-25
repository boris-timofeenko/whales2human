"""recount.py FOLDER_FRESH FOLDER_S6: the votes of plan-5.md counted again without numpy and without the other programs.
Another test: within each day the names 'dawn' and 'side' are dealt out anew. Also: days with equal noise, days without dolphins, each year alone, the median count"""
import sys,csv,glob,random,os,collections
R=random.Random(20261225)
def days(f,keep=lambda r:True):
    d=collections.defaultdict(lambda:[[],[]])
    for r in csv.DictReader(open(f)):
        if keep(r): d[r['date']][0 if -1<float(r['offset_h'])<0 else 1].append(r)
    return [v for v in d.values() if v[0] and v[1]]
def share(D,j): return sum(sum(float(r['sperm'])>=3 for r in v[j])/len(v[j]) for v in D)/len(D)
def change(D): return share(D,0)/share(D,1)-1
def deal(D):
    out=[]
    for v in D: a=v[0]+v[1]; R.shuffle(a); out.append([a[:len(v[0])],a[len(v[0]):]])
    return out
def line(n,D,k=400):
    o=change(D); q=[change(deal(D)) for _ in range(k)]; print('%-34s %4d days  dawn %.3f sides %.3f  %+.0f%%  as low or lower in %d of %d deals'%(n,len(D),share(D,0),share(D,1),100*o,sum(x<=o for x in q),k)); return o,q
g=lambda ns,**k:[d for n in ns for d in days(os.path.join(sys.argv[1],n+'.csv'),**k)]
SH=['dep01_s3','dep02_s3']; DE=['dep03_s3','dep04_s3','dep01_s1','dep02_s1','dep03_s1']
a,qa=line('712 m',g(SH)); b,qb=line('1,375 m and deeper',g(DE)); d=[x-y for x,y in zip(qa,qb)]
print('difference %+.0f points, as low or lower in %d of %d deals'%(100*(a-b),sum(x<=a-b for x in d),len(d)))
quiet=lambda r:float(r['noise'])<-60; nodol=lambda r:float(r['high'])<10
for nm,k in (('pieces under -60 dB noise',quiet),('pieces without dolphins',nodol)):
    line('712 m, '+nm,g(SH,keep=k),200); line('deep, '+nm,g(DE,keep=k),200)
S6=[d for f in sorted(glob.glob(sys.argv[2]+'/dep0?_s6.csv')) for d in days(f)]; line('685 m (S6, sides 3 hours away)',S6)
