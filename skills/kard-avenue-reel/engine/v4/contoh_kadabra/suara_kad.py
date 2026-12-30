"""Kadabra's voice: deeper pitch + larger throat, an under-voice, and a dark hall around it"""
import numpy as np,parselmouth,subprocess,sys,wave,scipy.signal as sg
from parselmouth.praat import call
import timeline as TL
SR=48000
def ld(p):
    r=subprocess.run(['ffmpeg','-loglevel','error','-i',p,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout; return np.frombuffer(r,np.float32).astype(float)
def geser(x,st,form,rng=.9):
    s=parselmouth.Sound(x,SR); p=s.to_pitch(time_step=.005,pitch_floor=70,pitch_ceiling=420); f=p.selected_array['frequency']; med=np.median(f[f>0])
    y=call(s,'Change gender',70,420,form,med*2**(st/12),rng,1.0).values[0]; y=np.pad(y,(0,max(0,len(x)-len(y))))[:len(x)]; return y,med
def ir(rt,lp,pre,seed):
    q=np.random.default_rng(seed); n=int(rt*1.3*SR); h=q.normal(0,1,n)*np.exp(-6.9*np.arange(n)/SR/rt); h=sg.sosfilt(sg.butter(2,[140,lp],'band',fs=SR,output='sos'),h); h=np.r_[np.zeros(int(pre*SR)),h]; return h/np.sqrt((h**2).sum())
def eq(x,lo,hi):
    a=sg.sosfilt(sg.butter(1,190,fs=SR,output='sos'),x); b=sg.sosfilt(sg.butter(1,5200,'high',fs=SR,output='sos'),x); return x+lo*a-hi*b
V={'A':dict(st=-2.5,form=.93,sub=.0,wet=.10,rt=.7),'B':dict(st=-4.5,form=.88,sub=.16,wet=.13,rt=1.5),'C':dict(st=-6.0,form=.84,sub=.24,wet=.20,rt=2.2)}
def bikin(var,x):
    """x: full mono VO. returns dry Kadabra (same length) and its stereo room send"""
    v=V[var]; dry=np.zeros_like(x); 
    for a,b in TL.KAD:
        i,j=int(a*SR),min(len(x),int(b*SR)); s=x[i:j]; y,med=geser(s,v['st'],v['form'])
        if v['sub']:
            z,_=geser(s,v['st']-12 if med*2**((v['st']-12)/12)>42 else v['st']-7,v['form']*.92,.7); z=sg.sosfilt(sg.butter(2,900,fs=SR,output='sos'),z); y=y+v['sub']*z
        y=eq(y,.35,-.35); y=y+.35*sg.sosfilt(sg.butter(2,[2000,4800],'band',fs=SR,output='sos'),y); y=np.tanh(y*1.4)/1.4
        k=np.sqrt((s**2).mean())/np.sqrt((y**2).mean()+1e-12); y*=k*1.05
        f=int(.02*SR); y[:f]*=np.linspace(0,1,f); y[-f:]*=np.linspace(1,0,f); dry[i:j]=y
    return ratakan(dry,x)
def ruang(d,var):
    v=V[var]; L=sg.fftconvolve(d,ir(v['rt'],2600,.045,1))[:len(d)]; R=sg.fftconvolve(d,ir(v['rt'],2600,.056,2))[:len(d)]
    e=np.zeros_like(d); n=int(.19*SR); e[n:]=d[:-n]*.16*v['wet']/.2; return np.stack([d+v['wet']*L+e,d+v['wet']*R+e*.8],1)
def keras(x):
    """loudness (dB) of the voiced part, low rumble ignored"""
    y=sg.sosfilt(sg.butter(2,60,'high',fs=SR,output='sos'),x); b=y[:len(y)//4800*4800].reshape(-1,4800); p=(b**2).mean(1); p=p[p>1e-5]; p=p[p>p.mean()*.1]; return 10*np.log10(p.mean())
LEBIH=1.5   # Kadabra sits this many dB above the narrator
def ratakan(dry,x):
    m=np.ones(len(x),bool)
    for a,b in TL.KAD: m[int(a*SR):int(b*SR)]=False
    tgt=keras(x[m])+LEBIH; pk=np.abs(x[m]).max(); o=dry.copy()
    for a,b in TL.KAD:
        i,j=int(a*SR),min(len(x),int(b*SR)); y=dry[i:j]; e=np.sqrt(np.maximum(sg.sosfiltfilt(sg.butter(1,2.2,fs=SR,output='sos'),y*y),1e-7)); r=np.sqrt((y*y)[e>.02].mean()); y=y*np.clip(r/np.maximum(e,r*.22),.6,1.7)**.5   # quiet words come up, loud ones settle
        for _ in range(4): y=y*10**((tgt-keras(y))/20); y=np.where(np.abs(y)>.7*pk,np.sign(y)*pk*(.7+.3*np.tanh((np.abs(y)/pk-.7)/.3)),y)
        o[i:j]=y
    return o
def susun(x,var):
    """narrator + Kadabra on the new timeline"""
    dry=bikin(var,x) if var else None; N=int((TL.END+.1)*SR); nar=np.zeros(N); kd=np.zeros(N)
    cut=[0]+[p for p,_ in TL.INS]+[len(x)/SR]
    for a,b in zip(cut,cut[1:]):
        i,j=int(a*SR),int(b*SR); o=int(TL.M(a+1e-6)*SR); s=x[i:j].copy(); t=np.arange(i,j)/SR; m=np.zeros(j-i)
        for p,q in TL.KAD: m[(t>=p)&(t<q)]=1
        n=min(j-i,N-o); nar[o:o+n]+=(s*(1-m if var else 1))[:n]
        if var: kd[o:o+n]+=(dry[i:j]*m)[:n]
    y=np.stack([nar,nar],1); return y+(ruang(kd,var) if var else 0)
def simpan(p,y):
    y=np.clip(y/max(1,np.abs(y).max()/.95),-1,1); w=wave.open(p,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32700).astype('<i2').tobytes()); w.close()
if __name__=='__main__':
    x=ld(TL.SRC)
    import kard; x,_=kard.ganti(x,24.824,.040)   # 'Part' -> 'Kard' in the closing line
    for v in (sys.argv[1] if len(sys.argv)>1 else 'B'):
        y=susun(x,v); simpan(f'vo_{v}.wav',y); f=lambda a,b:y[int(TL.M(a)*SR):int(TL.M(b)*SR)]
        # demo: narrator then Kadabra, so the difference is easy to judge
        simpan(f'demo_{v}.wav',np.concatenate([f(24.25,26.7),f(27.0,38.0),f(59.2,66.3)])); print(v,len(y)/SR)
