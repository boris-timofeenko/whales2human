"""Hourly table from the Gulf click archive: effort bins and click bins and clicks per site and hour (UTC)."""
import zipfile,re,csv,sys,collections
from multiprocessing import Pool
Z=sys.argv[1]; OUT=sys.argv[2]
R=re.compile(r'<Start>([\dT:-]{16})[^<]*</Start>\s*<Count>(\d+)</Count>.*?<Bin_Effort_sec>([\d.]+)<',re.S)
def one(n):
    t=zipfile.ZipFile(Z).read(n).decode(); t=t[t.find('<OnEffort>'):]
    s=n.split('/')[-1].split('_')[0]; d=collections.defaultdict(lambda:[0,0,0])
    for a,c,e in R.findall(t):
        if float(e)<=0: continue
        v=d[a[:13]]; v[0]+=float(e)/300; v[1]+=int(c)>0; v[2]+=int(c)
    return s,dict(d)
if __name__=='__main__':
    names=sorted(n for n in zipfile.ZipFile(Z).namelist() if n.endswith('.xml'))
    acc={}
    with Pool(4) as p:
        for s,d in p.imap_unordered(one,names):
            for h,v in d.items():
                w=acc.setdefault((s,h),[0,0,0]); w[0]+=v[0];w[1]+=v[1];w[2]+=v[2]
    with open(OUT,'w') as f:
        w=csv.writer(f); w.writerow('site hour effort pos clicks'.split())
        for k in sorted(acc): w.writerow([*k,*acc[k]])
    print(len(names),len(acc),sum(v[0] for v in acc.values()),sum(v[1] for v in acc.values()))
