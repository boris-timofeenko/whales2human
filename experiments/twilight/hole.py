"""hole.py s3a.csv ... : the vote of plan-3.md. Is dawn lower than the hour before and the hour after?"""
import sys,csv,collections,numpy as np
rng=np.random.default_rng(3)
def load(fs):
    D=collections.defaultdict(lambda:([],[],[]))
    for f in fs:
        for r in csv.DictReader(open(f)):
            o=float(r['offset_h']); D[f.split('/')[-1],r['date']][0 if o<-1 else 2 if o>0 else 1].append(r)
    return D
def test(d,n=20000):
    s=np.bincount(np.arange(len(d))//4,d); f=(rng.choice((-1,1),(n,len(s)))@s)/len(d); return d.mean(),f.std(),(1+(f<=d.mean()).sum())/(n+1)
def vote(D,val,name):
    x=np.array([[np.mean([val(r) for r in D[k][j]]) if D[k][j] else np.nan for j in range(3)] for k in sorted(D)]); x=x[np.isfinite(x).all(1)]; b,m,a=x.T; base=(b.mean()+a.mean())/2
    print('%-24s before %.3f dawn %.3f after %.3f, %d days'%(name,b.mean(),m.mean(),a.mean(),len(x)),end=' | ')
    for nm,q in (('both sides',(a+b)/2),('before',b),('after',a)): o,e,p=test(m-q); print('%s %+.0f%% (error %.0f%%) p %.4f'%(nm,100*o/q.mean(),100*e/q.mean(),p),end='; ')
    print()
if __name__=='__main__':
    D=load(sys.argv[1:]); f=lambda k,c:(lambda r:float(r[k])>=c)
    vote(D,f('sperm',3),'VOTE 3 clicks or more')
    for nm,k,c in (('1 or more','sperm',1),('6 or more','sperm',6),('dolphins','high',10)): vote(D,f(k,c),nm)
    for k in ('noise_low','noise','noise_high'): print(k,'before, dawn, after dB:',*['%.2f'%np.mean([float(r[k]) for i in D for r in D[i][j]]) for j in range(3)])
    for g in sys.argv[1:]: vote({k:v for k,v in D.items() if k[0]==g.split('/')[-1]},f('sperm',3),g.split('/')[-1])
