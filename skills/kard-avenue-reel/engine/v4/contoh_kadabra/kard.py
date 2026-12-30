"""closing line: the K of 'Kard' from the same speaker's own 'kartu', laid over the P-like onset"""
import numpy as np,scipy.signal as sg
SR=48000
def cari(x,a,b):
    y=x[int(a*SR):int(b*SR)]; m=int(.002*SR); e=np.array([20*np.log10(np.sqrt((y[i:i+m]**2).mean())+1e-6) for i in range(0,len(y)-m,m)]); j=[i for i in range(8,len(e)) if e[i]>e[i-8:i-1].max()+7 and e[i]>-40]; return a+(j[0] if j else 0)*m/SR,e
def ganti(x,don,vow,tv=78.332,xf=.012,g=1.):
    """don: donor burst time, vow: seconds of donor kept (burst + first vowel cycles)"""
    n=int(vow*SR); f=int(xf*SR); d=x[int((don-.003)*SR):int((don-.003)*SR)+n+f].copy()
    # line the vowel cycles up at the join
    j=int(tv*SR); ref=x[j:j+f]; best=max(range(-int(.0035*SR),int(.0035*SR)),key=lambda s:float((d[n:n+f]*x[j+s:j+s+f]).sum()/(np.linalg.norm(x[j+s:j+s+f])+1e-9))); j+=best
    k=np.sqrt((x[j:j+f]**2).mean())/np.sqrt((d[n:n+f]**2).mean()+1e-9); k=min(max(k,.5),2.2); d*=np.linspace(min(k,1.4),k,len(d))*g
    y=x.copy(); s=j-n; y[int(78.262*SR):s]*=np.linspace(1,.0,s-int(78.262*SR)); d[:48]*=np.linspace(0,1,48); y[s:j]=d[:n]; w=np.sin(np.linspace(0,np.pi/2,f))**2; y[j:j+f]=d[n:]*(1-w)+x[j:j+f]*w; return y,s/SR
if __name__=='__main__':
    from suara_kad import ld; import timeline as TL,parselmouth
    from faster_whisper import WhisperModel
    x=ld(TL.SRC); Ws=[WhisperModel(m,compute_type='int8',cpu_threads=1) for m in('small',)]
    for a,b in((30.80,31.0),(43.76,43.98),(79.15,79.24),(74.55,74.8),(75.15,75.35),(76.15,76.35),(67.72,67.95),(24.66,24.9)):
        don,_=cari(x,a,b); p=parselmouth.Sound(x[int((don-.05)*SR):int((don+.2)*SR)],SR).to_pitch(.005,75,400); f0=[p.get_value_at_time(.05+q) for q in(.04,.06,.08)]
        for vow in(.040,.065):
            y,s=ganti(x,don,vow); z=sg.resample_poly(y[int(77.3*SR):int(80.2*SR)],1,3).astype(np.float32)
            r=[[(w.word,round(w.probability,2)) for q in W.transcribe(z,language='id',word_timestamps=True)[0] for w in q.words][:3] for W in Ws]
            print(round(don,3),np.round(f0),vow,r,flush=True)
