import subprocess,re,numpy as np,sys,time,urllib.request
B='https://noaa-passive-bioacoustic.storage.googleapis.com/'
def rng(url,a,b,tries=3):
    for k in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(url,headers={'Range':'bytes=%d-%d'%(a,b)}),timeout=40).read()
        except Exception as e: err=e; time.sleep(1+k)
    raise err
def piece(key,size,sec,n=2_500_000,dur=3600.,head={}):
    """a few seconds of sound, sec seconds into the hour (place found by the share of bytes)"""
    u=B+key; h=rng(u,0,65535); # stream info only
    a=int(max(65536,min(size-n-1,size*sec/dur))); d=rng(u,a,a+n)
    # metadata blocks end at the first frame; keep only STREAMINFO marked as last block
    si=h[:4]+bytes([0x80])+h[5:8]+h[8:42]
    # first frame sync that ffmpeg accepts: let it search
    p=subprocess.run(['ffmpeg','-v','error','-f','flac','-i','-','-f','f32le','-ac','1','-'],input=si+d,capture_output=True)
    x=np.frombuffer(p.stdout,'<f4'); return x,p.stderr.decode()[:200]
if __name__=='__main__':
    k='boem/audio/boem_ngomexpam/rockhopper/dep01_s6/audio/80670GOMEX01_197K_S06_RH401_20180520_103104Z.flac'
    t=time.time(); x,e=piece(k,1317658409,1800); print(len(x)/197368,'s of sound',np.abs(x).max(),x.std(),'took',round(time.time()-t,1),e)
