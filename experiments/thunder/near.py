"""near.py out.csv nldn-tiles-*.csv.gz : strikes per UTC day within 15 km and in the ring of 60 to 120 km of each recorder"""
import sys,gzip,csv,collections,numpy as np
P={'GC':(27.556,-91.168),'MC':(28.85,-88.466),'DT':(25.533,-84.637),'MC later':(28.98,-88.468)}
C=collections.Counter()
for f in sys.argv[2:]:
    for l in gzip.open(f,'rt'):
        if l[0]=='#': continue
        d,x,y,n=l.split(','); x=float(x); y=float(y)
        if not(24<y<30.5 and -93<x<-83): continue
        for k,(la,lo) in P.items():
            r=111.2*np.hypot(y-la,(x-lo)*np.cos(np.radians(la)))
            if r<15: C[k,d,'near']+=int(n)
            elif 60<=r<120: C[k,d,'ring']+=int(n)
w=csv.writer(open(sys.argv[1],'w')); w.writerow(['site','day','near','ring'])
for k,d in sorted({(a,b) for a,b,_ in C}): w.writerow([k,d,C[k,d,'near'],C[k,d,'ring']])
