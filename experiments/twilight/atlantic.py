"""atlantic.py SpermWhale_5minBin.csv [--real]: the vote of plan-6.md. Without --real only false dawns are computed"""
import sys,datetime as D,numpy as np
from listen import suntimes
P=dict(HZ=(41.06,-66.35,890),OC=(40.23,-67.98,880),NC=(39.83,-69.98,900),BC=(39.19,-72.23,1000),WC=(38.37,-73.37,1040),NFC=(37.16,-74.47,1110),HAT=(35.30,-74.88,1210),GS=(33.67,-76.00,930),BP=(32.11,-77.09,950),BS=(30.58,-77.39,1050),JAX=(30.28,-80.22,750))
def read(f):
    L=open(f).read().split('\n'); h=[x.split('_')[-1] for x in L[0].strip().split(',')[1:]]; L=[l for l in L[1:] if l.strip()]
    assert L[0][:11]=='01-May-2016'; X=np.genfromtxt([l.split(',',1)[1] for l in L],delimiter=',',dtype='f4'); a=D.datetime.strptime(L[-1].split(',')[0],'%d-%b-%Y %H:%M:%S'); assert (a-D.datetime(2016,5,1)).total_seconds()/300==len(L)-1; return h,X
def hours(n,k,ev=0):
    t=(np.arange(n)+.5)/12; doy=np.array([(D.date(2016,5,1)+D.timedelta(days=int(i))).timetuple().tm_yday for i in range(n//288+2)]); s=suntimes(doy.astype(float),*P[k][:2])[ev][(t//24).astype(int)]; w=(t%24-s+12)%24-12; return w,((t-w)//96).astype(int)+1   # +1: the first evening of the record begins before its first block
WIN=((-2.5,-1.1),(-.7,0.),(.4,1.8))
def table(y,w,b,nb):
    """sums of bins with whales and of bins with effort for before, dawn and after, per block of four days"""
    ok=np.isfinite(y); return np.array([[np.bincount(b[m],y[m],nb),np.bincount(b[m],minlength=nb)] for m in (ok&(w>=l)&(w<u) for l,u in WIN)])   # 3 x 2 x blocks
def drop(T,wt=None):
    """T: list of tables per site. Sites weigh by their dawn bins"""
    o=np.zeros(3)
    for q in T:
        c=q.sum(2) if wt is None else q@wt
        if (c[:,1]>0).all(): o+=c[:,0]/c[:,1]*c[1,1]
    return o[1]/((o[0]+o[2])/2)-1
if __name__=='__main__':
    h,X=read(sys.argv[1]); n=len(X); nb=n//1152+3; rng=np.random.default_rng(6); REAL='--real' in sys.argv
    for ev,nm in ((0,'SUNRISE'),(1,'SUNSET')):
        for thr in (20,1):
            Y=[np.where(np.isfinite(X[:,j]),(X[:,j]>=thr)*1.,np.nan) for j in range(len(h))]; H=[hours(n,k,ev) for k in h]; sg=1 if ev==0 else -1
            def T(s,js): return [table(Y[j],(sg*H[j][0]-s+12)%24-12,H[j][1],nb) for j in js]
            al=range(len(h)); fake=np.array([drop(T(s,al)) for s in range(3,22)]); print('%s, bins with %d clicks or more: false hours mean %+.1f%%, error %.1f%%'%(nm,thr,100*fake.mean(),100*fake.std()))
            if ev==0 and thr==20: print('  bins with whales by site:',' '.join('%s %.3f'%(k,np.nanmean(y)) for k,y in zip(h,Y)))
            if not REAL: continue
            def show(name,js):
                t=T(0,js); b=np.array([drop(t,np.bincount(rng.integers(0,nb,nb),minlength=nb).astype(float)) for _ in range(2000)]); print('  %-22s %+.0f%% (%+.0f to %+.0f), one-sided p %.4f'%(name,100*drop(t),*100*np.nanpercentile(b,[2.5,97.5]),np.nanmean(b>=0)))
            show('VOTE all eleven' if ev==0 and thr==20 else 'all eleven',al)
            if thr==20:
                for j in sorted(al,key=lambda j:P[h[j]][2]): show('%s, %d m'%(h[j],P[h[j]][2]),[j])
                w=np.arange(-4,4.01,.5); print('  by half hours:',' '.join('%+.1f:%.3f'%(c,np.mean([np.nanmean(Y[j][abs(sg*H[j][0]-c)<=.25]) for j in al])) for c in w))
