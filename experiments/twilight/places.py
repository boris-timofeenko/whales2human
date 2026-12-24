"""places.py trains.csv.gz files.csv positions.csv: after the vote of plan-4.md, not planned. Is S6 different from the other places, or could one hole of the same size be everywhere?"""
import numpy as np
from deep import *
u,ix=np.unique(blk,return_inverse=True); g=np.random.default_rng(9); six=site=='s6'
def both(wt=None): return stat(six,w,wt)[0],stat(~six,w,wt)[0]
b=np.array([both(np.bincount(g.integers(0,len(u),len(u)),minlength=len(u))[ix].astype(float)) for _ in range(500)]); a,c=both(); q=b[:,0]-b[:,1]
print('S6 %+.0f%%, others %+.0f%%, difference %+.0f points (%+.0f to %+.0f), share of draws at zero or above %.3f'%(100*a,100*c,100*(a-c),*100*np.percentile(q,[2.5,97.5]),(q>=0).mean()))
print('share of draws in which the others fall by 18%% or more, as foreseen from S397G: %.3f'%(b[:,1]<=-.18).mean())
for x in np.unique(d): o=stat(d==x,w); print(x,'%+.0f%% before %.3f dawn %.3f after %.3f (%d dawn files, bottom %s m)'%(100*o[0],*o[1:],next(r['bottom_m'] for r in csv.DictReader(open(sys.argv[3])) if r['deployment']==x)))
