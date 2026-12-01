import json,re,subprocess,wave,numpy as np
W='/mnt/user-data/uploads/67c7a144-VO_ORI_1.wav'; SR=48000
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',W,'-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
out=subprocess.run(['ffmpeg','-hide_banner','-i',W,'-af','silencedetect=n=-35dB:d=0.25','-f','null','-'],capture_output=True,text=True).stderr
st=[float(v) for v in re.findall(r'silence_start: ([\d.]+)',out)]; en=[float(v) for v in re.findall(r'silence_end: ([\d.]+)',out)]
sil=[(s,e) for s,e in zip(st,en) if e<63.85]
A=json.load(open('align5.json')); ends=[b for a,b,t in A]
SPECIAL={0:.42,13:.62}   # after the hook, after "sambil tersenyum"
LEAD=.25
def cap(s):
    for i,b in enumerate(ends):
        if abs(s-b)<.06: return SPECIAL.get(i,.32)
    return .22
pieces=[np.zeros(int(LEAD*SR),np.float32)]; tmap=[]; cur=0.0; newt=LEAD
for s,e in sil:
    seg=x[int(cur*SR):int(s*SR)]; tmap.append((cur,s,newt)); pieces.append(seg); newt+=len(seg)/SR
    k=min(e-s,cap(s)); m=(s+e)/2; p=x[int((m-k/2)*SR):int((m+k/2)*SR)]; pieces.append(p); newt+=len(p)/SR; cur=e
seg=x[int(cur*SR):]; tmap.append((cur,len(x)/SR,newt)); pieces.append(seg)
y=np.concatenate(pieces); y=np.concatenate([y,np.zeros(int(.55*SR),np.float32)])
w=wave.open('assets/vo_reel1b.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes()); w.close()
def mp(t):
    for a0,b0,n0 in tmap:
        if a0-1e-3<=t<=b0+1e-3: return n0+(t-a0)
    return None
L=[[round(mp(a),3),round(mp(b),3),t] for a,b,t in A]
json.dump({'total':round(len(y)/SR,2),'lines':L},open('timeline6.json','w'),indent=1,ensure_ascii=False)
print(round(len(y)/SR,2)); [print(l) for l in L]
