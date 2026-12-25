"""bydepth.py FRESH S6 five.npz trains.csv.gz files.csv positions.csv: one measure everywhere. Dawn is 0.7 to 0.1 h before sunrise, sides 2.2 to 1.4 h before and 0.7 to 1.5 h after.
Raw sound where we listened, five-minute bins of S397G at MC, GC and DT. 95% from blocks of four days. S6 raw sound has sides 3 hours away and is marked so"""
import sys,csv,numpy as np,datetime as D
from hole import load
rng=np.random.default_rng(8)
def boot(x,n=4000,b=4):
    m=len(x)//b; i=rng.integers(0,m,(n,m)); s=np.nansum(x[:m*b].reshape(m,b,-1),1)[i].sum(1); return s
def out(nm,s,q): r=lambda v:v[...,0]/v[...,1]/((v[...,2]/v[...,3]+v[...,4]/v[...,5])/2)-1; print('%-28s %+.0f%% (%+.0f to %+.0f)'%(nm,100*r(s),*100*np.percentile(r(q),[2.5,97.5])))
def raw(nm,fs):
    DD=load(fs); x=[]
    for k in sorted(DD):
        b,m,a=[[float(r['sperm'])>=3 for r in v] for v in DD[k]]
        if m and (a or b): x.append([sum(m),len(m),sum(b),len(b),sum(a),len(a)])
    x=np.array(x,float); out(nm,x.sum(0),boot(x))
f,s6=sys.argv[1:3]
raw('S6 685 m, sides 3 h away',[s6+'/dep0%d_s6.csv'%i for i in (1,2,3,4)])
raw('S3 712 m',[f+'/dep01_s3.csv',f+'/dep02_s3.csv'])
z=np.load(sys.argv[3]); sys.argv=['gulf.py',sys.argv[3]]; import gulf
for k,nm in (('MC','MC 980 m, seen first'),('GC','GC 1100 m, seen first'),('DT','DT 1300 m, seen first')):
    a=z[k]; ok=np.isfinite(a[:,1])&(a[:,0]>=240); pos=ok&(a[:,1]>0); c=gulf.wrap(gulf.t%24-gulf.sun(k)[0]); day=((gulf.t-gulf.sun(k)[0]+12)//24).astype(int); N=day.max()+1; x=[]
    for lo,hi in ((-.7,-.1),(-2.2,-1.4),(.7,1.5)): w=(c>lo)&(c<hi); x+=[np.bincount(day[w&pos],minlength=N),np.bincount(day[w&ok],minlength=N)]
    x=np.array(x,float).T; out(nm,x.sum(0),boot(x))
raw('S3 1375 m',[f+'/dep03_s3.csv',f+'/dep04_s3.csv'])
raw('S1 1413 m',[f+'/dep01_s1.csv',f+'/dep02_s1.csv']); raw('S1 2148 m',[f+'/dep03_s1.csv'])
