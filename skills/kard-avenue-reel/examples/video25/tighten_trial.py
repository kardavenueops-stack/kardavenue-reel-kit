import json,subprocess,wave,numpy as np
SR=24000; A=json.load(open('align_trial.json')); P=A['P']; GAP=A['GAP']
SRC={}
def load(f):
    if f not in SRC: SRC[f]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
    return SRC[f]
PAD=.06; LEAD=.15; out=[np.zeros(int(LEAD*SR),np.float32)]; t=LEAD; L=[]
for i,(a,b,txt,k,f) in enumerate(P):
    x=load(f); a0=max(0,a-PAD); b0=min(len(x)/SR,b+PAD)
    if i+1<len(P) and P[i+1][4]==f: b0=min(b0,(b+P[i+1][0])/2)
    if i>0 and P[i-1][4]==f: a0=max(a0,(P[i-1][1]+a)/2)
    seg=x[int(a0*SR):int(b0*SR)].copy(); fl=int(.01*SR); seg[:fl]*=np.linspace(0,1,fl); seg[-fl:]*=np.linspace(1,0,fl)
    L.append([round(t+(a-a0),3),round(t+(b-a0),3),txt,k]); out.append(seg); t+=len(seg)/SR
    if i+1<len(P):
        g=max(0,GAP.get(k,.20)-2*PAD); n=int(g*SR)
        rt=x[int(b*SR):int(P[i+1][0]*SR)] if P[i+1][4]==f else x[int(b*SR):int(b*SR)+int(.3*SR)]
        rt=np.resize(rt[len(rt)//3:2*len(rt)//3] if len(rt)>30 else np.zeros(1,np.float32),n)*0.5 if n>0 else np.zeros(0,np.float32)
        out.append(rt.astype(np.float32)); t+=n/SR
    else: out.append(np.zeros(int(.5*SR),np.float32)); t+=.5
y=np.concatenate(out); w=wave.open('vo/vo_trial_tight.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes()); w.close()
json.dump({'total':round(len(y)/SR,2),'lines':L},open('timeline_trial.json','w'),ensure_ascii=False,indent=0)
print(round(len(y)/SR,2))
for l in L: print(l[0],l[1],l[3],l[2][:40])
