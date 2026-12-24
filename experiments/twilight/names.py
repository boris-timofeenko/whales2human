"""names.py positions.csv files.csv: names and start times of all hour files of the eighteen deployments, from the public bucket"""
import sys,csv,re,time,datetime as D,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor as T
B='https://noaa-passive-bioacoustic.storage.googleapis.com/?prefix=boem/audio/boem_ngomexpam/rockhopper/%s/audio/&max-keys=1000&marker=%s'
def get(u):
    for k in range(40):
        try: return urllib.request.urlopen(u,timeout=30).read().decode()
        except Exception as e: err=e; time.sleep(2)
    raise err
def f(d):
    m='';o=[]
    while 1:
        K=re.findall(r'<Key>([^<]+\.flac)</Key>',get(B%({'dep01_s9':'dep01_s9_1'}.get(d,d),urllib.parse.quote(m))))
        if not K: return o
        for k in K: v=re.search(r'_(\d{8})_(\d{6})Z',k); o.append((d,D.datetime.strptime(v[1]+v[2],'%Y%m%d%H%M%S').isoformat(),v[0][1:]))
        m=K[-1]
        if len(K)<1000: return o
ds=[r['deployment'] for r in csv.DictReader(open(sys.argv[1]))]
with T(4) as p: R=[x for r in p.map(f,ds) for x in r]
w=csv.writer(open(sys.argv[2],'w')); w.writerow(('deployment','start','name')); w.writerows(R); print(len(R),{d:sum(x[0]==d for x in R) for d in ds})
