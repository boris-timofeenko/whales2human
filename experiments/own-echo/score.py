"""score.py DIR prefix,prefix [--plant share] : does a sperm whale keep its next click off the echo of the surface?
DIR has one .npy per tag from split.py: time in s and depth in m of each click (S429C)."""
import sys,glob,os,numpy as np
rng=np.random.default_rng(150); W=.015; Z=300; S=np.round(np.arange(-.10,.1001,.01),3)
def load(f):
    x=np.load(f); t,z=x[:,0],x[:,1]; k=np.r_[True,np.diff(t)>.02]; return t[k],z[k]
def one(t,z,c,plant=0):
    g=np.diff(t); out=np.zeros((2,len(S)))
    keep=np.ones(len(t),bool)
    for q,s in enumerate(np.r_[0,S] if plant else S):
        tau=2*z/c*(1+s); e=t+tau; j=np.searchsorted(t,e); ok=(j>0)&(j<len(t))&(z>Z); i=np.where(ok)[0]; j=j[ok]
        G=t[j]-t[j-1]; ii=g[np.minimum(i,len(g)-1)]; m=(G>.35)&(G<2.5)&(ii>.35)&(ii<2.5); i,j,G,ee=i[m],j[m],G[m],e[i[m]]
        d=np.minimum(ee-t[j-1],t[j]-ee); hit=d<W; w=np.minimum(1,2*W/G)
        if plant and q==0:   # leave out a share of the true meetings, as an avoiding whale would
            bad=i[hit&(rng.random(len(hit))<plant)]; keep[bad]=False; continue
        o=q-1 if plant else q; u=keep[i]; out[0,o]=hit[u].sum(); out[1,o]=w[u].sum()
    return out
def dip(M):
    """meetings at the true delay (scale off by 2% at most) against a straight line through 4 to 10% on both sides"""
    r=M[0]/M[1]; far=abs(S)>.035; near=abs(S)<.025; p=np.polyfit(S[far],r[far],2); v=r[near]/np.polyval(p,S[near])-1; return v.min(),v[len(v)//2],r
if __name__=='__main__':
    F=[f for f in sorted(glob.glob(sys.argv[1]+'/*.npy')) if any(os.path.basename(f).startswith(p) for p in sys.argv[2].split(','))]
    plant=float(sys.argv[4]) if '--plant' in sys.argv else 0
    X=[]
    for f in F:
        t,z=load(f)
        if (z>Z).sum()<500: continue
        X.append(one(t,z,1510. if len(sys.argv)<4 or '--plant' in sys.argv else float(sys.argv[3]),plant))
    X=np.array(X); a,b,r=dip(X.sum(0)); B=[dip(X[rng.integers(0,len(X),len(X))].sum(0))[1] for _ in range(1000)]
    print('%d tags, %d meetings expected by an even spread; at the true delay %+.2f%% (95%% over tags %+.2f to %+.2f), lowest within 2%% %+.2f%%'%(len(X),X[:,1,10].sum(),100*b,*(100*np.quantile(B,[.025,.975])),100*a),'planted' if plant else '')
