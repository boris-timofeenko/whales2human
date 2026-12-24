"""Votes of plan.md: talk.py gulf-codas-minutes.csv [gulf-codas-second.csv]"""
import sys,csv,numpy as np,datetime as D
rng=np.random.default_rng(2447); LAT,LON=28.0,-88.5
def suntimes(day):
    y=2*np.pi*((day-1)+.5)/365.
    eq=229.18*(.000075+.001868*np.cos(y)-.032077*np.sin(y)-.014615*np.cos(2*y)-.040849*np.sin(2*y))
    de=.006918-.399912*np.cos(y)+.070257*np.sin(y)-.006758*np.cos(2*y)+.000907*np.sin(2*y)-.002697*np.cos(3*y)+.00148*np.sin(3*y)
    la=np.radians(LAT); ha=np.degrees(np.arccos(np.cos(np.radians(90.833))/(np.cos(la)*np.cos(de))-np.tan(la)*np.tan(de)))/15
    noon=12-LON/15-eq/60; return noon-ha,noon+ha
wrap=lambda x:(x+12)%24-12
R=list(csv.DictReader(open(sys.argv[1]))); T=[D.datetime.fromisoformat(r['hour']) for r in R]
h=np.array([t.hour+t.minute/60+t.second/3600+25/3600 for t in T]); doy=np.array([t.timetuple().tm_yday for t in T]); sr,ss=suntimes(doy)
n=lambda k:np.array([int(float(r[k] or 0)) for r in R])
clicks,coda,run,clear=n('clicks'),n('coda'),n('run'),n('clear')
day=np.array([(t-D.datetime(2018,5,1)).days for t in T])
print(len(R),'pieces, with clicks',(clicks>0).sum(),'three=',sum(n('three')),{k:int(n(k).sum()) for k in ('coda','run','three','train','long','clear')})
def quiet(hh):
    a=wrap(hh-sr); y=clicks>0; return y[(a>-.9)&(a<.1)].mean()/y[(abs(a)>2.5)&(abs(a)<4)].mean()-1
def twi(hh): a,b=wrap(hh-sr),wrap(hh-ss); return ((a>-1)&(a<.5))|((b>-.5)&(b<1))
rich=(coda+run>=3)&(clear>=2); print('rich pieces',rich.sum())
seen=np.array([(t.month,t.day)==(7,7) or (t.month,t.day,t.hour) in ((6,28,10),(7,9,10),(7,4,0)) for t in T])
def talk(hh,m): return (twi(hh)&m).sum()
def turn(f,k=10000):
    out=[]
    for _ in range(k): out.append(f((h+rng.integers(0,24,day.max()+1)[day])%24))
    return np.array(out)
q=quiet(h); Q=turn(quiet,4000); print('1 QUIET first light against 2.5 to 4 h away: %+.0f%%, by chance %.0f to %.0f%%, one-sided p %.4f'%(100*q,*(100*np.quantile(Q,[.025,.975])),(1+(Q<=q).sum())/(len(Q)+1)))
for nm,m in (('2 TALK the vote, without the hours seen',rich&~seen),('   all 49',rich),('   any coda of four clicks or more',(coda>0)&~seen)):
    a=talk(h,m); A=turn(lambda x:talk(x,m)); print('%s: %d of %d in twilight, by chance %.1f (%.0f to %.0f), one-sided p %.4f'%(nm,a,m.sum(),A.mean(),*np.quantile(A,[.025,.975]),(1+(A>=a).sum())/(len(A)+1)))
a,b=wrap(h-sr),wrap(h-ss)
print('hours of the rich pieces from sunrise:',sorted(np.round(a[rich],1))); print('from sunset:',sorted(np.round(b[rich],1)))
print('share of pieces with clicks, rich pieces, by hour from sunrise'); 
for i in range(-12,12): m=(a>=i-.5)&(a<i+.5); print('%+d %.2f %d'%(i,(clicks[m]>0).mean(),rich[m].sum()),end=' | ')
print()
if len(sys.argv)>2:
    J=[r for r in csv.DictReader(open(sys.argv[2])) if r['yes']]; print('second look columns',list(J[0]),len(J))
