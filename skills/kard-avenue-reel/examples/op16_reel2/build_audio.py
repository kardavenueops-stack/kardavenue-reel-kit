import numpy as np, subprocess, wave, json
SR=48000
def load(path, ss=None, to=None):
    cmd=['ffmpeg','-v','error']+(['-ss',str(ss)] if ss is not None else [])+(['-to',str(to)] if to is not None else [])+['-i',path,'-ac','1','-ar',str(SR),'-f','s16le','-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.int16).astype(np.float32)/32768
import sys
T=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'timeline.json'))
L=int(T['total']*SR); vo_tr=np.zeros(L,np.float32); cl_tr=np.zeros(L,np.float32)
def put(tr,x,at,fade=.04):
    n=len(x); f=int(fade*SR); x=x.copy()
    if f: x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f)
    a=int(at*SR); tr[a:a+n]+=x[:max(0,min(n,L-a))]
for cl in T['clips']:
    f,s,e,at=cl[:4]; g=cl[4] if len(cl)>4 else T.get('clip_rms',0.11)
    c=load(f,s,e); c=c/ (np.sqrt(np.mean(c**2))+1e-6)*g; put(cl_tr,c,at,.25)
def save(p,x):
    w=wave.open(p,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes()); w.close()
save('clip_audio.wav',cl_tr)
print('clip audio ok')
