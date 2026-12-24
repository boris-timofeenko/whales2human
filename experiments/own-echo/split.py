import sys,numpy as np,collections
d=collections.defaultdict(list)
for l in open(sys.argv[1]):
    a=l.split()
    if len(a)<4 or a[0]=='"sss"': continue
    try: d[a[2].strip('"')].append((float(a[1]),float(a[3])))
    except ValueError: pass
for k,v in d.items():
    x=np.array(v); x=x[np.argsort(x[:,0],kind='stable')]; np.save(sys.argv[2]+'/'+k+'.npy',x)
print(len(d),sum(map(len,d.values())))
for k in sorted(d): print(k,len(d[k]),end='; ')
