import sys,numpy as np
from gulf import *
def el(k):
    y=2*np.pi*((t/24)%365.2425)/365.2425
    eq=229.18*(.000075+.001868*np.cos(y)-.032077*np.sin(y)-.014615*np.cos(2*y)-.040849*np.sin(2*y))
    de=.006918-.399912*np.cos(y)+.070257*np.sin(y)-.006758*np.cos(2*y)+.000907*np.sin(2*y)-.002697*np.cos(3*y)+.00148*np.sin(3*y)
    h=np.radians(15*(t%24+lon[k]/15+eq/60-12)); la=np.radians(lat[k]); return np.degrees(np.arcsin(np.sin(la)*np.sin(de)+np.cos(la)*np.cos(de)*np.cos(h))),h
yr=2010+t/8766
for k in ('GC','MC','DT'):
    a=z[k]; ok=np.isfinite(a[:,1])&(a[:,0]>=240); c=np.nan_to_num(a[:,1]); sr,ss,noon=sun(k); w=wrap(t%24-sr); v=wrap(t%24-ss)
    def dip(pos,m,w):
        q=ok&m; A=pos[q&(w>-.67)&(w<0)].mean(); B=pos[q&(((w>-4)&(w<-2.5))|((w>2.5)&(w<4)))].mean(); return 100*(A/B-1)
    def dusk(pos,m):
        q=ok&m; A=pos[q&(v>0)&(v<.67)].mean(); B=pos[q&(((v>-4)&(v<-2.5))|((v>2.5)&(v<4)))].mean(); return 100*(A/B-1)
    T=np.ones(N,bool); pos=1.*(c>0)
    print('==',k,'dawn %.0f dusk %.0f'%(dip(pos,T,w),dusk(pos,T)))
    print(' by year dawn',' '.join('%d:%+.0f'%(y,dip(pos,(yr>=y)&(yr<y+1),w)) for y in range(2010,2018)),'| dusk',' '.join('%d:%+.0f'%(y,dusk(pos,(yr>=y)&(yr<y+1))) for y in range(2010,2018)))
    mo=((t/24)%365.25/30.44).astype(int); print(' by quarter dawn',' '.join('%+.0f'%dip(pos,(mo//3)==q,w) for q in range(4)),'dusk',' '.join('%+.0f'%dusk(pos,(mo//3)==q) for q in range(4)))
    print(' by loudness of the bin (clicks at least 1,5,20,50,100,200):',' '.join('%+.0f'%dip(1.*(c>=q),T,w) for q in (1,5,20,50,100,200)),'dusk',' '.join('%+.0f'%dusk(1.*(c>=q),T) for q in (1,5,20,50,100,200)))
    print(' classes:',' '.join('%d: %+.0f (n %d)'%(j,dip(1.*(np.nan_to_num(a[:,j])==1),T,w),(a[:,j]==1).sum()) for j in (2,3,4)))
    e,h=el(k); mor=h<0
    print(' by sun height, morning:',' '.join('%d:%+.0f'%(x,100*(pos[ok&mor&(e>=x)&(e<x+3)].mean()/pos[ok].mean()-1)) for x in range(-36,36,3)))
    print(' by sun height, evening:',' '.join('%d:%+.0f'%(x,100*(pos[ok&~mor&(e>=x)&(e<x+3)].mean()/pos[ok].mean()-1)) for x in range(-36,36,3)))
    # does a visit stop and go on? within days with clicks both 2.5-4 h before and after
    d=np.floor((t-sr)/24+.5).astype(int); B=np.bincount(d[ok&(w>-4)&(w<-2.5)],pos[ok&(w>-4)&(w<-2.5)],minlength=d.max()+1); A=np.bincount(d[ok&(w<4)&(w>2.5)],pos[ok&(w<4)&(w>2.5)],minlength=d.max()+1); M=np.bincount(d[ok&(w>-.67)&(w<0)],pos[ok&(w>-.67)&(w<0)],minlength=d.max()+1); n=np.bincount(d[ok&(w>-.67)&(w<0)],minlength=d.max()+1)
    s=(B>=9)&(A>=9)&(n>=7); print(' mornings with whales before and after: %d, share of bins with clicks before %.2f, in the last 40 min of night %.2f, after %.2f; fully silent %d'%(s.sum(),B[s].mean()/18,(M[s]/n[s]).mean(),A[s].mean()/18,(M[s]==0).sum()))
