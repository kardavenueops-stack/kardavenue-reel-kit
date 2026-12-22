import json,re,subprocess,wave,numpy as np
SR=24000; W='vo1.wav'
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',W,'-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
out=subprocess.run(['ffmpeg','-hide_banner','-i',W,'-af','silencedetect=n=-32dB:d=0.18','-f','null','-'],capture_output=True,text=True).stderr
st=[float(v) for v in re.findall(r'silence_start: ([\d.]+)',out)]; en=[float(v) for v in re.findall(r'silence_end: ([\d.]+)',out)]
sil=[(s,e) for s,e in zip(st,en) if e<len(x)/SR-.05 and s>.05]
TL=json.load(open('timeline.json'))
ends=[l['t1'] for l in TL['lines']]
CH={12.22:.42,33.85:.40,52.68:.40,65.50:.40}
def cap(s):
    for b in ends:
        if abs(s-b)<.12:
            for k,v in CH.items():
                if abs(k-b)<.05: return v
            return .32
    return .20
LEAD=.12
pieces=[np.zeros(int(LEAD*SR),np.float32)]; tmap=[]; cur=0.0; newt=LEAD
for s,e in sil:
    seg=x[int(cur*SR):int(s*SR)]; tmap.append((cur,s,newt)); pieces.append(seg); newt+=len(seg)/SR
    k=min(e-s,cap(s)); m=(s+e)/2; p=x[int((m-k/2)*SR):int((m+k/2)*SR)]; pieces.append(p); newt+=len(p)/SR; cur=e
seg=x[int(cur*SR):]; tmap.append((cur,len(x)/SR,newt)); pieces.append(seg)
y=np.concatenate(pieces)
w=wave.open('vo_tight.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes()); w.close()
def mp(t):
    for a0,b0,n0 in tmap:
        if a0-1e-3<=t<=b0+1e-3: return n0+(t-a0)
    best=min(tmap,key=lambda r:min(abs(t-r[0]),abs(t-r[1]))); return best[2]+(min(max(t,best[0]),best[1])-best[0])
for l in TL['lines']:
    l['t0']=round(mp(l['t0']),2); l['t1']=round(mp(l['t1']),2)
    if 'sub' in l: l['sub']=[[round(mp(a),2),round(mp(b),2)] for a,b in l['sub']]
TL['dur']=round(len(y)/SR,2); TL['vo']='vo_tight.wav'; TL['tmap']=tmap
json.dump(TL,open('timeline_tight.json','w'),indent=1)
print(TL['dur']); [print(l['n'],l['t0'],l['t1'],l.get('sub','')) for l in TL['lines']]
