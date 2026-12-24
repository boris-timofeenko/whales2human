import numpy as np,datetime as D,sys
from zoneinfo import ZoneInfo
z=np.load(sys.argv[1]); T0=D.datetime(2010,1,1)
N=len(z['GC']); t=(np.arange(N)+.5)/12  # hours
lon={'DT':-84.64,'GC':-91.17,'MC':-88.47}; lat={'DT':25.53,'GC':27.56,'MC':28.9}
def sun(k):
    """UTC hour of sunrise and sunset for every bin (NOAA short formula)"""
    y=2*np.pi*((t/24)%365.2425)/365.2425
    eq=229.18*(.000075+.001868*np.cos(y)-.032077*np.sin(y)-.014615*np.cos(2*y)-.040849*np.sin(2*y))
    de=.006918-.399912*np.cos(y)+.070257*np.sin(y)-.006758*np.cos(2*y)+.000907*np.sin(2*y)-.002697*np.cos(3*y)+.00148*np.sin(3*y)
    la=np.radians(lat[k]); ha=np.degrees(np.arccos(np.cos(np.radians(90.833))/(np.cos(la)*np.cos(de))-np.tan(la)*np.tan(de)))
    noon=12-lon[k]/15-eq/60; return noon-ha/15,noon+ha/15,noon
off=np.array([ (T0+D.timedelta(hours=float(h))).replace(tzinfo=D.timezone.utc).astimezone(ZoneInfo('America/Chicago')).utcoffset().total_seconds()/3600 for h in range(0,N//12,24)]); off=np.repeat(off,24*12)[:N]
def wrap(x): return (x+12)%24-12
def prof(c,pos,ok,w):
    b=np.floor(wrap(c)/w).astype(int); m=ok; k=b-b.min(); n=np.bincount(k[m]); s=np.bincount(k[m],pos[m]); return (np.arange(len(n))+b.min()+.5)*w,s/np.maximum(n,1),n
if __name__=='__main__':
  for k in ('GC','MC','DT'):
    a=z[k]; ok=np.isfinite(a[:,1])&(a[:,0]>=240); pos=np.where(a[:,1]>0,1.,0.); sr,ss,noon=sun(k); base=pos[ok].mean()
    print('==',k,'sunrise UTC %.2f to %.2f'%(sr.min(),sr.max()))
    x,p,n=prof(t%24-sr,pos,ok,.25); print(' sunrise, quarter hours:',' '.join('%+.2f:%+.0f'%(u,100*(v/base-1)) for u,v in zip(x,p) if -3.2<u<3.2))
    x,p,n=prof(t%24-ss,pos,ok,.25); print(' sunset:',' '.join('%+.2f:%+.0f'%(u,100*(v/base-1)) for u,v in zip(x,p) if -3.2<u<3.2))
    # which clock makes the morning dip sharpest? likelihood of a free profile (20 min) in the 8 h around mean sunrise
    msr=sr.mean(); C={'sun':t%24-sr,'solar noon clock':t%24-noon+(noon.mean()-msr),'UTC clock':t%24-msr,'Texas legal clock':t%24+off-(msr-5.6)}
    day=(t//24).astype(int); 
    for lo,hi,nm,CC in ((-4,4,'morning',C),(-4,4,'evening',{'sun':t%24-ss,'solar noon clock':t%24-noon+(noon.mean()-ss.mean()),'UTC clock':t%24-ss.mean(),'Texas legal clock':t%24+off-(ss.mean()-5.6)})):
        r=[]
        for q,c in CC.items():
            w=wrap(c); sel=ok&(w>lo)&(w<hi); b=np.floor((w[sel]-lo)*3).astype(int); y=pos[sel]
            n=np.bincount(b,minlength=24); s=np.bincount(b,y,minlength=24); p=s/n; r.append('%s var %.2f dip %.0f%% at %+.1f'%(q,1e4*np.average((p-p.mean())**2)/base**2*1e0,100*(p.min()/base-1),lo+(p.argmin()+.5)/3))
        print(' ',nm,' | '.join(r))
    # dip centre by season: slope on sunrise time
    qs=np.quantile(sr,np.linspace(0,1,7)); rows=[]
    for i in range(6):
        m=ok&(sr>=qs[i])&(sr<=qs[i+1]); h=t%24; hh=np.arange(8.5,15,.1); f=np.array([pos[m&(abs(h-u)<.5)].mean() for u in hh]); rows.append((sr[m].mean(),hh[f.argmin()],100*(f.min()/pos[m].mean()-1)))
    print('  by season: mean sunrise UTC, time of the lowest hour, depth%:',' '.join('(%.2f %.2f %.0f)'%r for r in rows),'slope %.2f'%np.polyfit([r[0] for r in rows],[r[1] for r in rows],1)[0])
