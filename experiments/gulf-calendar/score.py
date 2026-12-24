"""Do sperm whales in the Gulf of Mexico keep a human week, and do they leave in magnetic storms?

score.py hours.csv kp.txt --control   only calendars of 6 and 8 days and shifted storms, plus planted effects
score.py hours.csv kp.txt --real      the planned votes
hours.csv comes from hours.py (S397G), kp.txt from GFZ Potsdam.
"""
import sys,csv,datetime as D,numpy as np
from zoneinfo import ZoneInfo
CT=ZoneInfo('America/Chicago'); rng=np.random.default_rng(1443)
T0=D.datetime(2010,1,1); NH=24*365*8
def load(p):
    X={}
    for r in csv.DictReader(open(p)):
        if r['site'] not in X: X[r['site']]=[np.zeros(NH),np.zeros(NH),np.zeros(NH)]
        i=int((D.datetime.strptime(r['hour'],'%Y-%m-%dT%H')-T0).total_seconds()//3600)
        for k,n in enumerate(('effort','pos','clicks')): X[r['site']][k][i]+=float(r[n])
    return X
# hour of the local week for each UTC hour: 0 is Saturday 00:00 in Texas and Louisiana
UT=[T0+D.timedelta(hours=i) for i in range(NH)]
LOC=[u.replace(tzinfo=D.timezone.utc).astimezone(CT) for u in UT]
LH=np.array([l.hour for l in LOC])
def share(e,p,a,b,mask=None):
    e,p=e[a:b],p[a:b]
    if mask is not None: e,p=e[mask[a:b]],p[mask[a:b]]
    s=e.sum(); full=12*len(e)
    return (p.sum()/s) if len(e) and s>=.8*full else np.nan
def contrasts(X,starts,mask=None,use=1):
    """one row per 'week', one column per site: days 1-2 minus the 2.5 days on each side"""
    out=[]
    for s in starts:
        if s-60<0 or s+108>NH: continue
        row=[]
        for k in sorted(X):
            e,p=X[k][0],X[k][use]
            m=share(e,p,s,s+48,mask); a=share(e,p,s-60,s,mask); b=share(e,p,s+48,s+108,mask)
            row.append(m-(a+b)/2)
        out.append(row)
    return np.array(out)
def vote(C,n=20000):
    """sign flips of whole blocks of four weeks, all sites together"""
    g=np.arange(len(C))//4; ok=np.isfinite(C); s=np.array([np.nansum(C[g==i]) for i in range(g.max()+1)]); N=ok.sum()
    obs=s.sum()/N; f=rng.choice((-1,1),(n,len(s)))@s/N
    return obs,f.std(),(1+(abs(f)>=abs(obs)-1e-15).sum())/(n+1),N
def saturdays(period=7,off=0):
    i0=next(i for i,l in enumerate(LOC) if l.weekday()==5 and l.hour==0)
    if period==7 and off==0: return [i for i,l in enumerate(LOC) if l.weekday()==5 and l.hour==0]
    return list(range(i0+off*24,NH,period*24))
def level(X,use=1): return np.mean([X[k][use].sum()/X[k][0].sum() for k in X])
def kp(p):
    K=np.full(NH//24,np.nan)
    for l in open(p):
        if l[0]=='#': continue
        v=l.split(); i=(D.datetime(int(v[0]),int(v[1]),int(v[2]))-T0).days
        if 0<=i<len(K): K[i]=max(map(float,v[7:15]))
    return K
def storms(K,thr=6,quiet=4):
    """first day with Kp of 6 or more after four days with none above 4+"""
    return [i for i in range(quiet,len(K)-4) if K[i]>=thr-.01 and (K[i-quiet:i]<5-.01).all()]
def daily(X,use=1):
    out=[]
    for k in sorted(X):
        e=X[k][0].reshape(-1,24).sum(1); p=X[k][use].reshape(-1,24).sum(1); out.append(np.where(e>=.8*288,p/np.maximum(e,1),np.nan))
    return np.array(out)
def after(Y,days):
    v=[]
    for d in days:
        if d-3<0 or d+3>Y.shape[1]: continue
        a=Y[:,d:d+3]; b=Y[:,d-3:d]; ok=np.isfinite(a).all(1)&np.isfinite(b).all(1)
        v+=list(a[ok].mean(1)-b[ok].mean(1))
    return np.array(v)
def stormvote(X,K,shift=0,n=2000):
    Y=daily(X); days=storms(np.roll(K,shift)); v=after(Y,days); obs=v.mean()
    f=np.array([after(Y,storms(np.roll(K,int(s)))).mean() for s in rng.integers(30,len(K)-30,n)])
    return obs,f.std(),(1+(abs(f-f.mean())>=abs(obs-f.mean())).sum())/(n+1),len(v),len(days)
if __name__=='__main__':
    X=load(sys.argv[1]); K=kp(sys.argv[2]); L=level(X)
    print('sites',{k:(int(X[k][0].sum()/12),round(X[k][1].sum()/X[k][0].sum(),3)) for k in X},'mean share',round(L,3))
    day=(LH>=6)&(LH<18)
    if '--control' in sys.argv:
        for P in (6,8):
            for o in range(P):
                r=vote(contrasts(X,saturdays(P,o))); print('period',P,'shift',o,'contrast %+.1f%% of the mean, error %.1f%%, p %.3f, n %d'%(100*r[0]/L,100*r[1]/L,r[2],r[3]))
        for sh in (200,500,800,1100,1400,1700):
            r=stormvote(X,K,sh,400); print('storms moved by',sh,'change %+.1f%%, error %.1f%%, p %.3f, n %d of %d storms'%(100*r[0]/L,100*r[1]/L,*r[2:]))
        print('storms in the record',len(storms(K)))
    if '--real' in sys.argv:
        for nm,m,u in (('WEEK all hours',None,1),('week, 06 to 18 local',day,1),('week, 18 to 06 local',~day,1),('week, clicks per bin',None,2)):
            lv=level(X,u); C=contrasts(X,saturdays(),m,u); r=vote(C); print('%-24s %+.1f%% of the mean, error %.1f%%, p %.4f, n %d'%(nm,100*r[0]/lv,100*r[1]/lv,r[2],r[3]),'by site',{k:round(100*np.nanmean(C[:,j])/lv,1) for j,k in enumerate(sorted(X))})
        C=contrasts(X,saturdays()); h=len(C)//2; print('first half %+.1f%%, second half %+.1f%%'%(100*np.nanmean(C[:h])/L,100*np.nanmean(C[h:])/L))
        C=contrasts(X,saturdays(),day)-contrasts(X,saturdays(),~day); r=vote(C); print('day contrast minus night contrast %+.1f%%, error %.1f%%, p %.4f'%(100*r[0]/L,100*r[1]/L,r[2]))
        r=stormvote(X,K); print('STORMS change %+.1f%%, error %.1f%%, p %.4f, n %d of %d storms'%(100*r[0]/L,100*r[1]/L,*r[2:]))
