"""lisvote.py a.csv b.csv ...: the vote of plan-2.md"""
import sys,csv,collections,numpy as np
rng=np.random.default_rng(12000); DAWN={-.6,-.45,-.3,-.15}
def load(fs):
    D=collections.defaultdict(lambda:([],[]))
    for f in fs:
        for r in csv.DictReader(open(f)): D[f.split('/')[-1],r['date']][0 if float(r['offset_h']) in DAWN else 1].append(r)
    return D
def vote(D,val,n=20000):
    k=sorted(D); x=np.array([[np.mean([val(r) for r in D[i][j]]) if D[i][j] else np.nan for j in (0,1)] for i in k]); ok=np.isfinite(x).all(1); x=x[ok]; d=x[:,0]-x[:,1]
    b=np.arange(len(d))//4; s=np.bincount(b,d); f=(rng.choice((-1,1),(n,len(s)))@s)/len(d); o=d.mean()
    return o/x[:,1].mean(),x[:,0].mean(),x[:,1].mean(),f.std()/x[:,1].mean(),(1+(f<=o).sum())/(n+1),(1+(abs(f)>=abs(o)).sum())/(n+1),len(d)
if __name__=='__main__':
    D=load(sys.argv[1:]); g=lambda k:(lambda r:float(r[k]))
    for nm,v in (('VOTE sperm whale, 3 clicks or more',lambda r:float(r['sperm'])>=3),('one or more',lambda r:float(r['sperm'])>=1),('six or more',lambda r:float(r['sperm'])>=6),('dolphins, 10 high clicks or more',lambda r:float(r['high'])>=10)):
        r=vote(D,v); print('%-36s %+.0f%% (dawn %.3f, away %.3f), error %.0f%%, one-sided p %.4f, two-sided %.4f, %d days'%(nm,100*r[0],r[1],r[2],100*r[3],*r[4:]))
    for k in ('noise_low','noise','noise_high'):
        a=[float(r[k]) for i in D for r in D[i][0]]; b=[float(r[k]) for i in D for r in D[i][1]]; print(k,'dawn minus away %+.2f dB'%(np.mean(a)-np.mean(b)))
    for f in sys.argv[1:]: E={k:v for k,v in D.items() if k[0]==f.split('/')[-1]}; r=vote(E,lambda r:float(r['sperm'])>=3); print(f.split('/')[-1],'%+.0f%% %.3f %.3f, %d days'%(100*r[0],r[1],r[2],r[6]))
