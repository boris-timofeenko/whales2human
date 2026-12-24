"""score.py hours.csv near.csv --control | --real : clicks on days with lightning over the recorder"""
import sys,csv,numpy as np,datetime as D
rng=np.random.default_rng(300); T0=D.date(2010,1,1); ND=365*8
E={};P={};C={}
for r in csv.DictReader(open(sys.argv[1])):
    i=(D.date.fromisoformat(r['hour'][:10])-T0).days; k=r['site']
    for d,n in ((E,'effort'),(P,'pos'),(C,'clicks')): d.setdefault(k,np.zeros(ND))[i]+=float(r[n])
A={k:np.zeros((2,ND)) for k in E}
for r in csv.DictReader(open(sys.argv[2])):
    d=D.datetime.strptime(r['day'],'%Y%m%d').date(); i=(d-T0).days; k=r['site']
    if i>=ND: continue
    if k=='MC' and d>=D.date(2014,1,1): continue
    if k=='MC later':
        if d<D.date(2014,1,1): continue
        k='MC'
    A[k][:,i]+=(int(r['near']),int(r['ring']))
Y={k:np.where(E[k]>=.8*288,P[k]/np.maximum(E[k],1),np.nan) for k in E}
def diff(k,sh,which=0,least=30):
    a=np.roll(A[k],sh,1); hot=(a[0]>=least) if which==0 else ((a[1]>=1000)&(a[0]==0)); calm=(a[0]==0) if which==0 else ((a[0]==0)&(a[1]<50)); out=[]
    for i in np.where(hot)[0]:
        j=[q for q in range(max(0,i-7),min(ND,i+8)) if calm[q] and np.isfinite(Y[k][q])]
        if np.isfinite(Y[k][i]) and len(j)>=3: out.append(Y[k][i]-Y[k][j].mean())
    return out
def score(sh,**a): v=[x for k in Y for x in diff(k,sh,**a)]; return np.mean(v),len(v)
L=np.mean([P[k].sum()/E[k].sum() for k in E])
if '--control' in sys.argv:
    f=np.array([score(int(s))[0] for s in rng.integers(40,ND-40,300)]); print('days with 30 strikes or more',{k:int((A[k][0]>=30).sum()) for k in A},'error %.1f%% of the mean share %.3f, middle %+.1f%%'%(100*f.std()/L,L,100*f.mean()/L))
if '--real' in sys.argv:
    for nm,a in (('VOTE lightning within 15 km, 30 strikes or more',{}),('100 strikes or more',{'least':100}),('10 or more',{'least':10}),('control: 1,000 strikes 60 to 120 km away, none near',{'which':1})):
        o,n=score(0,**a); f=np.array([score(int(s),**a)[0] for s in rng.integers(40,ND-40,1500 if not a else 400)])
        print('%s: %+.1f%%, error %.1f%%, two-sided p %.4f, %d days'%(nm,100*o/L,100*f.std()/L,(1+(abs(f-f.mean())>=abs(o-f.mean())).sum())/(len(f)+1),n),{k:(round(100*np.mean(diff(k,0,**a))/(P[k].sum()/E[k].sum()),1),len(diff(k,0,**a))) for k in Y})
