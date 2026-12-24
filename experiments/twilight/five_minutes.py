"""five-minute arrays per site saved once"""
import sys,zipfile,re,numpy as np,datetime as D
Z=sys.argv[1]; T0=D.datetime(2010,1,1); N=12*24*365*8
R=re.compile(r'<Detection>(.*?)</Detection>',re.S)
def g(b,k):
    m=re.search('<'+k+r'>([^<]*)<',b); return m.group(1) if m else None
z=zipfile.ZipFile(Z); o={}; names=set()
for n in sorted(z.namelist()):
    if not n.endswith('.xml'): continue
    s=n.split('/')[-1][:2]; a=o.setdefault(s,np.full((N,5),np.nan,'f4')); t=z.read(n).decode(); t=t[t.find('<OnEffort>'):]
    for b in R.findall(t):
        st=g(b,'Start'); i=int((D.datetime.strptime(st[:16],'%Y-%m-%dT%H:%M')-T0).total_seconds()//300)
        c=[float(g(b,k)) if g(b,k) not in (None,'') else np.nan for k in ('Bin_Effort_sec','Count')]
        ex=re.findall(r'<(\w*(?:Female|Male|Animal|Mid|Large|Small|Social|Class|Size)\w*)>([^<]*)<',b); names|={x for x,_ in ex}
        v=c+[float(y) if y not in('','NaN') else np.nan for _,y in ex][:3]; a[i,:len(v)]=v
print(names); np.savez_compressed(sys.argv[2],**o); print({k:(np.isfinite(v[:,1]).sum(),(v[:,1]>0).sum()) for k,v in o.items()})
