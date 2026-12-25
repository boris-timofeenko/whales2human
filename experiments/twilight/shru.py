"""shru.py SET out.csv OFFSETS WORKERS [every]: clicks in half a minute of sound at the two moorings of Woods Hole (SHRU, 9,766 Hz), at set hours from sunrise. SET is like 2018_slope"""
import sys,re,csv,subprocess,time,urllib.parse,numpy as np,datetime as D
from concurrent.futures import ProcessPoolExecutor
from scipy.signal import butter,sosfiltfilt,find_peaks
import piece as PC,listen as L
FS=9766; LEN=13743.895; SEC=30.; P={'canyon':(28.4099,-89.7845),'slope':(28.5253,-89.2990)}
HI=butter(4,(2500,4700),'band',fs=FS,output='sos'); LO=butter(4,(600,1500),'band',fs=FS,output='sos')
def rng(u,a,b):
    for i in range(20):
        try: return PC.rng(u,a,b)
        except Exception as e: err=e; time.sleep(2)
    raise err
def frame(d,bs):
    """first true frame header in d: (place, sample number)"""
    i=0
    while 1:
        i=d.find(b'\xff\xf8',i)
        if i<0 or i>len(d)-20: return None
        c=d[i+4]; n=0 if c<128 else 8-(c^255).bit_length()
        if n!=1 and n<7 and all(x>>6==2 for x in d[i+5:i+4+max(n,1)]):
            v=c if n==0 else c&(0x7f>>n)
            for x in d[i+5:i+4+max(n,1)]: v=v<<6|x&63
            k=i+4+max(n,1); e=d[i+2]>>4; k+={6:1,7:2}.get(e,0); r=d[i+2]&15; k+={12:1,13:2,14:2}.get(r,0); crc=0
            for x in d[i:k]:
                crc^=x
                for _ in range(8): crc=(crc<<1^7 if crc&128 else crc<<1)&255
            if crc==d[k] and v*bs<LEN*FS*1.01: return i,v*bs
        i+=1
def sound(key,size,sec):
    """four channels, SEC seconds from second sec of the file; the frame numbers give the true time"""
    u=PC.B+key; h=rng(u,0,65535); bs=h[8]<<8|h[9]; rate=size/LEN; a=max(65536,int(size*sec/LEN))
    for _ in range(6):
        d=rng(u,a,min(size-1,a+90000)); f=frame(d,bs)
        if f is None: return None,None
        off=sec-f[1]/FS
        if 0<=off<3: break
        a=max(65536,min(size-100000,int(a+(off-1.2)*rate)))
    else: return None,None
    n=int((SEC+5)*rate*1.5); d=rng(u,a+f[0],min(size-1,a+f[0]+n)); si=h[:4]+bytes([0x80])+h[5:8]+h[8:42]
    p=subprocess.run(['ffmpeg','-v','error','-f','flac','-i','-','-f','f32le','-'],input=si+d,capture_output=True)
    x=np.frombuffer(p.stdout,'<f4'); x=x[:len(x)//4*4].reshape(-1,4)[:int(SEC*FS)]; return x,f[1]/FS
def clicks(x):
    """clicks at one hydrophone: short peaks 13 dB over the median in 2.5 to 4.7 kHz, 0.12 s apart at least"""
    y,z=sosfiltfilt(HI,x)**2,sosfiltfilt(LO,x)**2; k=20; n=len(y)//k; a=y[:n*k].reshape(n,k).mean(1); b=z[:n*k].reshape(n,k).mean(1); m,l=np.median(a),np.median(b)
    if m<=0: return 0,0,0.,0.
    s=np.convolve(a,np.ones(3)/3,'same'); p,_=find_peaks(s,height=20*m,distance=60); q,_=find_peaks(s,height=10*m,distance=60)
    return len(p),len(q),10*np.log10(m),10*np.log10(l+1e-30)
def files(SET):
    y,x=SET.split('_'); out={}; m=''
    pre='boem/audio/boem_ngomexpam/shru_%s/boem_ngomexpam_shru_%s_%s/audio/'%(y,y,x)
    while 1:
        for i in range(30):
            try: t=urllib.request.urlopen(PC.B+'?prefix=%s&max-keys=1000&marker=%s'%(pre,urllib.parse.quote(m)),timeout=40).read().decode(); break
            except Exception: time.sleep(3)
        K=re.findall(r'<Key>([^<]+\.flac)</Key>.*?<Size>(\d+)</Size>',t)
        for k,s in K: v=re.search(r'SHRU_(\d{4})_(\d{4})_(\d{6})',k); out[D.datetime.strptime(v[1]+v[2]+v[3],'%Y%m%d%H%M%S')]=(k,int(s))
        if '<NextMarker>' not in t: break
        m=re.search('<NextMarker>([^<]+)',t)[1]
    return sorted((a,*b) for a,b in out.items())
def job(a):
    o,day,key,size,sec=a
    try:
        x,at=sound(key,size,sec)
        if x is None or len(x)<.9*SEC*FS: return a,None
        return a,[round(at,1)]+[round(float(v),2) for c in range(4) for v in clicks(x[:,c].astype(float))]
    except Exception as e: return a,None
def jobs(F,offs,la,lo,every=1):
    T=np.array([(f[0]-D.datetime(2017,1,1)).total_seconds() for f in F]); a,b=F[1][0],F[-1][0]; J=[]
    for i in range(1,(b-a).days+1,every):
        d=D.datetime(a.year,a.month,a.day)+D.timedelta(days=i); s=L.suntimes(d.timetuple().tm_yday,la,lo)[0]
        for o in offs:
            w=(d-D.datetime(2017,1,1)).total_seconds()+3600*(s+o); i_=np.searchsorted(T,w)-1; sec=w-T[i_]
            if 0<=i_<len(F) and F[i_][2]>1e8 and 5<sec<LEN-SEC-10: J.append((o,d.date().isoformat(),F[i_][1],F[i_][2],sec))
    return J
if __name__=='__main__':
    SET,out,offs,wk=sys.argv[1:5]; F=files(SET); J=jobs(F,[float(x) for x in offs.split(',')],*P[SET.split('_')[1]],int(sys.argv[5]) if len(sys.argv)>5 else 1); n=0
    with open(out,'w') as h, ProcessPoolExecutor(int(wk)) as p:
        w=csv.writer(h); w.writerow(['offset_h','date','at']+['%s%d'%(k,c) for c in range(4) for k in ('n13_','n10_','hi_','lo_')])
        for a,r in p.map(job,J):
            if r: w.writerow([a[0],a[1],*r]); n+=1
            if n%50==0: h.flush()
    print(SET,F[0][0],F[-1][0],'files',len(F),'asked',len(J),'read',n)
