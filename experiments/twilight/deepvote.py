"""deepvote.py FOLDER: the votes of plan-5.md. FOLDER holds dep01_s3.csv and so on from sites.py"""
import sys,glob,numpy as np
from hole import load,test
SH=('dep01_s3','dep02_s3'); DE=('dep03_s3','dep04_s3','dep01_s1','dep02_s1','dep03_s1'); rng=np.random.default_rng(5)
def days(names):
    D=load([sys.argv[1]+'/'+n+'.csv' for n in names]); x=np.array([[np.mean([float(r['sperm'])>=3 for r in D[k][j]]) if D[k][j] else np.nan for j in range(3)] for k in sorted(D)]); return x[np.isfinite(x).all(1)]
def rel(x): return x[:,1].mean()/((x[:,0]+x[:,2]).mean()/2)-1
def boot(x,n=5000):
    b=len(x)//4; i=rng.integers(0,b,(n,b)); s=x[:b*4].reshape(b,4,3).sum(1)[i].sum(1); return s[:,1]/((s[:,0]+s[:,2])/2)-1
a,c=days(SH),days(DE); o,e,p=test(a[:,1]-(a[:,0]+a[:,2])/2); A,C=boot(a),boot(c)
for nm,x,q in (('712 m',a,A),('1,375 m and deeper',c,C)): print('%-20s %+.0f%% (%+.0f to %+.0f), before %.3f dawn %.3f after %.3f, %d days'%(nm,100*rel(x),*100*np.percentile(q,[2.5,97.5]),*x.mean(0),len(x)))
print('VOTE 1, hole at 712 m: one-sided p %.4f'%p); print('VOTE 2, 712 m falls more than the deep places: %+.0f points (%+.0f to %+.0f), one-sided p %.4f'%(100*(rel(a)-rel(c)),*100*np.percentile(A-C,[2.5,97.5]),(A>=C).mean()))
