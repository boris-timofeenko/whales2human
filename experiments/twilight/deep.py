"""deep.py trains.csv.gz files.csv positions.csv [--real]: the vote of plan-4.md on the hour table of T-2666"""
import sys,csv,gzip,datetime as D,numpy as np
from listen import suntimes
REAL='--real' in sys.argv; T0=D.datetime(2018,1,1); rng=np.random.default_rng(4)
P={r['deployment']:(float(r['latitude']),float(r['longitude'])) for r in csv.DictReader(open(sys.argv[3]))}
P['dep02_s7']=(P['dep02_s7'][0],P['dep01_s7'][1])   # the archive gives -82.257 there, a slip for -89.257
W={(r['recorder'],r['file']) for r in csv.DictReader(gzip.open(sys.argv[1],'rt')) if int(r['clicks'])>=25 and float(r['jitter'])<.045 and float(r['pace'])<1.2}
rows=[]; hit=0
for r in csv.DictReader(open(sys.argv[2])):
    d=r['deployment']; a=D.datetime.fromisoformat(r['start']); la,lo=P[d]; h=(a-T0).total_seconds()/3600+15/3600; day=a.timetuple().tm_yday
    k=(d,a.strftime('%Y%m%d_%H%M%SZ')); y=k in W; hit+=y; sr=suntimes(day,la,lo)[0]; rows.append((d,h,(h%24-sr+12)%24-12,y))
d=np.array([r[0] for r in rows]); h=np.array([r[1] for r in rows]); w=np.array([r[2] for r in rows]); y=np.array([r[3] for r in rows],float); site=np.array([x[6:8] for x in d]); blk=((h-w)//96).astype(int)
def stat(sel,w,wt=None):
    """dawn minus mean of both sides, percent of the sides; deployments weigh by their dawn files"""
    wt=np.ones(len(w)) if wt is None else wt; o=0; b=0; n=0; S=[]
    for q in np.unique(d[sel]):
        m=sel&(d==q); f=lambda l,u:(lambda g:(np.sum(wt[g]*y[g])/max(wt[g].sum(),1e-9),wt[g].sum()))(m&(w>=l)&(w<u))
        (B,_),(M,k),(A,_)=f(-2.5,-1.1),f(-.7,0),f(.4,1.8); S.append((k*B,k*M,k*A,k))
    B,M,A,n=np.sum(S,0); return M/((A+B)/2)-1,B/n,M/n,A/n,n
def boot(sel,w,n=1000):
    u,ix=np.unique(blk,return_inverse=True); return np.array([stat(sel,w,np.bincount(rng.integers(0,len(u),len(u)),minlength=len(u))[ix].astype(float))[0] for _ in range(n)])
def shifted(w,s): return (w-s+12)%24-12
if __name__=='__main__':
    print('hour files',len(y),'with a train',int(y.sum()),'table rows matched',hit,'of',len(W)); print({s:(int((site==s).sum()),round(y[site==s].mean(),3)) for s in np.unique(site)})
    new=site!='s6'; fake=np.array([stat(new,shifted(w,s))[0] for s in range(3,22)]); print('error from 19 false dawns %.1f%%, bootstrap at a false dawn %.1f%%'%(100*fake.std(),100*boot(new,shifted(w,8),200).std()))
    if REAL:
        for nm,sel in (('VOTE S1 S3 S7 S9',new),('S6',~new),*[(s,site==s) for s in ('s1','s3','s7','s9')],('all five',np.ones(len(y),bool))):
            o=stat(sel,w); b=boot(sel,w,2000 if nm[0]=='V' else 500); print('%-18s %+.0f%% (%+.0f to %+.0f) one-sided p %.4f | before %.3f dawn %.3f after %.3f, %d dawn files'%(nm,100*o[0],*100*np.percentile(b,[2.5,97.5]),(b>=0).mean(),*o[1:]))
        print('false dawns, S1 S3 S7 S9:',' '.join('%+d h %+.0f%%'%(s,100*v) for s,v in zip(range(3,22),fake)))
        for nm,sel in (('S1 S3 S7 S9',new),('S6',~new)): print('by half hours from sunrise,',nm,' '.join('%+.2f:%.3f'%(c,y[sel&(abs(w-c)<=.25)].mean()) for c in np.arange(-4.25,4.3,.5)))
