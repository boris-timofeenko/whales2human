"""slope.py trains.csv.gz files.csv positions.csv: exploratory, made after places.py was seen. The dawn change against the depth of the bottom"""
from deep import *
B={r['deployment']:float(r['bottom_m']) for r in csv.DictReader(open(sys.argv[3]))}; b=np.array([B[x] for x in d]); u,ix=np.unique(blk,return_inverse=True); g=np.random.default_rng(12)
G={'440 m (S7)':b<600,'685 to 712 m (S6, S3 to May 2019)':(b>600)&(b<800),'of these S3 alone':(b==712),'1,067 m (S9 to May 2019)':b==1067,'1,375 m and deeper (S1, S3, S9)':b>1300}
for hour,nm in ((w,'SUNRISE'),(None,'SUNSET')):
    if hour is None: ss=np.array([suntimes((T0+D.timedelta(hours=float(x))).timetuple().tm_yday,*P[k])[1] for x,k in zip(h,d)]); hour=((h%24)-ss+12)%24-12; hour=-hour   # mirrored: minutes after sunset take the place of minutes before sunrise
    print(nm)
    for k,sel in G.items():
        o=stat(sel,hour); q=np.array([stat(sel,hour,np.bincount(g.integers(0,len(u),len(u)),minlength=len(u))[ix].astype(float))[0] for _ in range(300)]); fake=np.array([stat(sel,shifted(hour,s))[0] for s in range(3,22)]); print('  %-36s %+.0f%% (%+.0f to %+.0f) | false hours: mean %+.0f%%, error %.0f%% | %.3f %.3f %.3f, %d files'%(k,100*o[0],*100*np.percentile(q,[2.5,97.5]),100*fake.mean(),100*fake.std(),*o[1:]))
