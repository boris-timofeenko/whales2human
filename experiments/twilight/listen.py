import sys,re,csv,time,urllib.parse,numpy as np,datetime as D
from concurrent.futures import ProcessPoolExecutor
from scipy.signal import butter,sosfilt,find_peaks
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from piece import piece,B
import urllib.request
FS=197368
SA=butter(4,(3000,15000),'band',fs=FS,output='sos'); SB=butter(4,(25000,80000),'band',fs=FS,output='sos'); SL=butter(4,(1000,3000),'band',fs=FS,output='sos')
def env(s,x):
    y=sosfilt(s,x)**2; n=len(y)//98; return y[:n*98].reshape(n,98).mean(1)  # half a millisecond
def clicks(x):
    x=x[FS//5:]; a,b,l=env(SA,x),env(SB,x),env(SL,x); ma,mb=np.median(a),np.median(b)
    s=np.convolve(a,np.ones(3)/3,'same'); p,_=find_peaks(s,height=20*ma,distance=120)   # 13 dB, 60 ms apart
    low=[i for i in p if a[max(0,i-3):i+4].max()/ma > b[max(0,i-3):i+4].max()/mb]
    q,_=find_peaks(b,height=20*mb,distance=20)
    db=lambda v:10*np.log10(v+1e-20)
    return dict(sec=len(x)/FS,sperm=len(low),other=len(p)-len(low),high=len(q),noise_low=db(np.median(l)),noise=db(ma),noise_high=db(mb))
def files(dep='dep01_s6'):
    out=[]; m=''
    while 1:
        t=urllib.request.urlopen(B+'?prefix=boem/audio/boem_ngomexpam/rockhopper/%s/audio/&max-keys=1000&marker=%s'%(dep,urllib.parse.quote(m)),timeout=40).read().decode()
        K=re.findall(r'<Key>([^<]+\.flac)</Key>.*?<Size>(\d+)</Size>',t)
        if not K: break
        out+=[(k,int(s)) for k,s in K]; m=out[-1][0]
        if '<NextMarker>' not in t: break
    F=[]
    for k,s in out:
        v=re.search(r'_(\d{8})_(\d{6})Z',k); F.append((D.datetime.strptime(v[1]+v[2],'%Y%m%d%H%M%S'),k,s))
    return sorted(F)
def job(a):
    tag,when,key,size,sec=a
    try: x,_=piece(key,size,sec); r=clicks(x) if len(x)>3*FS else None
    except Exception as e: r=None
    return tag,when,r
def suntimes(day,LAT=28.0,LON=-88.5):
    y=2*np.pi*((day-1)+.5)/365.
    eq=229.18*(.000075+.001868*np.cos(y)-.032077*np.sin(y)-.014615*np.cos(2*y)-.040849*np.sin(2*y))
    de=.006918-.399912*np.cos(y)+.070257*np.sin(y)-.006758*np.cos(2*y)+.000907*np.sin(2*y)-.002697*np.cos(3*y)+.00148*np.sin(3*y)
    la=np.radians(LAT); ha=np.degrees(np.arccos(np.cos(np.radians(90.833))/(np.cos(la)*np.cos(de))-np.tan(la)*np.tan(de)))/15
    noon=12-LON/15-eq/60; return noon-ha,noon+ha
def jobs(F,days,offs,ref=0):
    T=np.array([(f[0]-D.datetime(2017,1,1)).total_seconds()/3600 for f in F]); J=[]
    for d in days:
        s=suntimes(d.timetuple().tm_yday)[ref]
        for o in offs:
            w=(d-D.datetime(2017,1,1)).total_seconds()/3600+s+o; i=np.searchsorted(T,w)-1
            if i<0 or i>=len(F): continue
            sec=(w-T[i])*3600
            if sec<3580: J.append((o,d.date().isoformat(),F[i][1],F[i][2],sec))
    return J
DAWN=(-.6,-.45,-.3,-.15); REST=(-3.5,-2.75,2.75,3.5)
if __name__=='__main__':   # listen.py dep01_s6 out.csv
    F=files(sys.argv[1]); d0,d1=F[0][0],F[-1][0]; days=[D.datetime(d0.year,d0.month,d0.day)+D.timedelta(days=i) for i in range((d1-d0).days+2)]
    J=jobs(F,days,DAWN+REST); w=csv.writer(open(sys.argv[2],'w')); n=0
    with ProcessPoolExecutor(int(sys.argv[3]) if len(sys.argv)>3 else 4) as p:
        for tag,when,r in p.map(job,J):
            if n==0 and r: w.writerow(['offset_h','date',*r]); 
            if r: w.writerow([tag,when,*[round(float(v),2) for v in r.values()]]); n+=1
    print(sys.argv[1],d0,d1,'pieces asked',len(J),'read',n)
