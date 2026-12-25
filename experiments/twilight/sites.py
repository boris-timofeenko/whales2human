"""sites.py dep01_s3 out.csv [workers]: listen.py at new places (plan-3.md): own place of the sun, times close to sunrise on both sides"""
import sys,csv,datetime as D
import time,piece as PC,listen as L
from concurrent.futures import ProcessPoolExecutor
_r=PC.rng
def patient(f,n):
    def g(*a,**k):
        for i in range(n):
            try: return f(*a,**k)
            except Exception as e: err=e; time.sleep(3)
        raise err
    return g
PC.rng=patient(_r,15); L.files=patient(L.files,60)   # the archive refuses now and then; added after dep01_s3 was read, the clicks are counted as before
P={'s1':(27.643,-89.243),'s3':(28.011,-89.675),'s6':(28.389,-89.685),'dep02_s9_2':(28.660,-88.830),'dep03_s9':(28.180,-88.835),'dep04_s9':(28.180,-88.835)}   # S9 added for plan-7.md
DAWN=(-.6,-.45,-.3,-.15); SIDES=(-2.1,-1.5,.75,1.35)
if __name__=='__main__':
    dep,out=sys.argv[1:3]; la,lo=P[dep] if dep in P else P[dep.split('_')[1]]; f=L.suntimes; L.suntimes=lambda day:f(day,la,lo)
    F=L.files(dep); a,b=F[0][0],F[-1][0]; days=[D.datetime(a.year,a.month,a.day)+D.timedelta(days=i) for i in range((b-a).days+2)]; J=L.jobs(F,days,DAWN+SIDES); n=0
    with open(out,'w') as h, ProcessPoolExecutor(int(sys.argv[3]) if len(sys.argv)>3 else 4) as p:
        w=csv.writer(h)
        for tag,when,r in p.map(L.job,J):
            if not r: continue
            if n==0: w.writerow(['offset_h','date',*r])
            w.writerow([tag,when,*[round(float(v),2) for v in r.values()]]); n+=1
            if n%50==0: h.flush()
    print(dep,a,b,'pieces asked',len(J),'read',n)
