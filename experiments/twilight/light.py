"""light.py five.npz folder_with_power_files [--real]: moonrise and cloudy mornings (plan-light.md). Without --real only errors are printed."""
import sys,csv,glob,numpy as np
from gulf import z,t,N,sun,wrap,lat,lon
REAL='--real' in sys.argv; rng=np.random.default_rng(4)
def moon(k):
    """height of the moon in degrees and its lit share, for every bin (low precision formulas of the Astronomical Almanac)"""
    d=t/24+3653-.5; T=d/36525; s=lambda a,b:np.sin(np.radians(a+b*T)); c=lambda a,b:np.cos(np.radians(a+b*T))   # days from noon 1 Jan 2000
    L=218.32+481267.881*T+6.29*s(135,477198.87)-1.27*s(259.3,-413335.36)+.66*s(235.7,890534.22)+.21*s(269.9,954397.74)-.19*s(357.5,35999.05)-.11*s(186.5,966404.03)
    B=5.13*s(93.3,483202.02)+.28*s(228.2,960400.89)-.28*s(318.3,6003.15)-.17*s(217.6,-407332.21)
    P=.9508+.0518*c(135,477198.87)+.0095*c(259.3,-413335.36)+.0078*c(235.7,890534.22)
    g=np.radians(357.528+.9856003*d); S=280.46+.9856474*d+1.915*np.sin(g)+.02*np.sin(2*g); e=np.radians(23.439)
    l,b=np.radians(L),np.radians(B); x=np.cos(b)*np.cos(l); y=np.cos(e)*np.cos(b)*np.sin(l)-np.sin(e)*np.sin(b); w=np.sin(e)*np.cos(b)*np.sin(l)+np.cos(e)*np.sin(b)
    ra,de=np.arctan2(y,x),np.arcsin(w); st=np.radians((280.46062+360.98564737*d+lon[k])%360); la=np.radians(lat[k])
    h=np.degrees(np.arcsin(np.sin(la)*np.sin(de)+np.cos(la)*np.cos(de)*np.cos(st-ra)))-P; lit=(1-np.cos(b)*np.cos(l-np.radians(S)))/2; return h,lit
def rises(k):
    h,lit=moon(k); sr,ss,_=sun(k); u=np.where((h[:-1]<-.6)&(h[1:]>=-.6))[0]+1
    v=np.where((h[:-1]>=-.6)&(h[1:]<-.6))[0]+1
    def dark(i): # hours since sunset and to sunrise
        return (t[i]-ss[i])%24,(sr[i]-t[i])%24
    f=lambda q,m:np.array([i for i in q if lit[i]>=m and dark(i)[0]>3.6 and dark(i)[1]>4.1 and dark(i)[0]+dark(i)[1]<16])
    return f(u,.6),f(v,.6)
def residual(k):
    a=z[k]; ok=np.isfinite(a[:,1])&(a[:,0]>=240); pos=np.where(a[:,1]>0,1.,0.); sr,ss,_=sun(k); w=np.floor(((t-ss)%24)*3).astype(int)
    m=np.bincount(w[ok],pos[ok],72)/np.bincount(w[ok],minlength=72); r=np.where(ok,pos-m[w],np.nan); return r,pos[ok].mean(),ok,pos
IN=np.arange(0,15); OUT=np.r_[np.arange(-30,-12),np.arange(24,42)]   # 0 to 75 min after moonrise; 2.5 to 1 h before, 2 to 3.5 h after
def moonvote():
    for nm,j in (('moonrise',0),('moonset',1)):
        O=0; n=0; Q=0; per=[]
        for k in ('GC','MC'):
            r,base,_,_=residual(k); ev=rises(k)[j]
            def val(sh):
                e=ev+sh*288; e=e[(e>40)&(e<N-60)]; A=r[e[:,None]+IN]; B=r[e[:,None]+OUT]; g=np.isfinite(A).mean(1)*np.isfinite(B).mean(1)>.6; return np.nanmean(A[g],1)-np.nanmean(B[g],1)
            v=val(0); null=[val(s) for s in list(range(-14,-4))+list(range(5,15))+[s+29 for s in range(5,25)]+[s-29 for s in range(-24,-4)]]
            per.append((k,len(v),v.mean()/base,np.std([x.mean() for x in null])/base,np.sum(v)/base,[x.sum()/base for x in null]))
        n=sum(p[1] for p in per); o=sum(p[4] for p in per)/n; q=np.array([sum(p[5][i] for p in per) for i in range(len(per[0][5]))])/n
        print(nm,'nights',[(p[0],p[1]) for p in per],'error of the vote %.1f%%'%(100*q.std()),end=' ')
        if REAL: print('RESULT %+.1f%%, z %.2f, share of shifted moons as low %.3f | by site'%(100*o,(o-q.mean())/q.std(),(q<=o).mean()),[(p[0],'%+.1f%% (%.1f)'%(100*p[2],100*p[3])) for p in per],end='')
        print()
def clouds(k,folder):
    R={}
    for f in glob.glob(folder+'/'+k+'-*.csv'):
        for r in csv.reader(open(f)):
            if len(r)==7 and r[0].isdigit(): R[tuple(map(int,r[:4]))]=(float(r[4]),float(r[5]))
    import datetime as D
    sr=sun(k)[0]; days=N//288; out=np.full(days,np.nan)
    for d in range(days):
        h=int(np.floor(sr[d*288]))+1; q=D.datetime(2010,1,1)+D.timedelta(days=d); a=R.get((q.year,q.month,q.day,h))   # first full hour after sunrise
        if a and a[1]>20 and a[0]>=0: out[d]=a[0]/a[1]
    return out
def cloudvote(folder):
    W=np.arange(-18,19); num=[]; tot=None; cells=[]
    for k in ('GC','MC'):
        r,base,ok,pos=residual(k); sr=sun(k)[0]; p=np.where(ok,pos,np.nan); C=clouds(k,folder); c0=np.array([int(d*288+sr[d*288]*12) for d in range(N//288)]); g=(c0>20)&(c0<N-20); X=np.full((len(c0),37),np.nan); X[g]=p[c0[g][:,None]+W]
        good=np.isfinite(X).all(1)&np.isfinite(C); T=X[good].mean(0); T=np.convolve(np.pad(T,2,'edge'),np.ones(5)/5,'valid'); dT=np.gradient(T)
        D=np.stack([T,np.ones(37),W/18.,-dT],1)   # scale, level, slope, shift later by one bin
        H=np.linalg.pinv(D)[3]; s=np.where(good,np.nan_to_num(X)@H,np.nan)*5   # minutes later
        cells.append((k,s,C,good))
    def val(sh):
        a=[];b=[]
        for k,s,C,g in cells:
            c=np.roll(C,sh); q=np.isfinite(s)&np.isfinite(c); a.append(s[q&(c<.5)]); b.append(s[q&(c>.8)])
        a=np.concatenate(a); b=np.concatenate(b); return a.mean()-b.mean(),len(a),len(b)
    o=val(0); null=np.array([val(s)[0] for s in list(range(-60,-4))+list(range(5,61))]); print('cloudy mornings',o[1],'clear',o[2],'error %.1f min'%null.std(),end=' ')
    if REAL: print('RESULT cloudy later by %+.1f min, z %.2f, share of shifted days as late %.3f'%(o[0],(o[0]-null.mean())/null.std(),(null>=o[0]).mean()),end='')
    print()
if __name__=='__main__':
    h,l=moon('MC'); i=int(((__import__('datetime').datetime(2011,3,19,18)-__import__('datetime').datetime(2010,1,1)).total_seconds())/300); print('check: full moon of 19 March 2011, lit %.4f'%l[i])
    moonvote()
    if not REAL: cloudvote(sys.argv[2])
