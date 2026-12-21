import json,re,subprocess,wave,numpy as np,sys
W=sys.argv[1]; OUT=sys.argv[2]; SR=24000
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',W,'-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
out=subprocess.run(['ffmpeg','-hide_banner','-i',W,'-af','silencedetect=n=-32dB:d=0.18','-f','null','-'],capture_output=True,text=True).stderr
st=[float(v) for v in re.findall(r'silence_start: ([\d.]+)',out)]; en=[float(v) for v in re.findall(r'silence_end: ([\d.]+)',out)]
sil=[(s,e) for s,e in zip(st,en) if e<len(x)/SR-.05]
# line ends (start of the silence after each line) from the landmark-checked map
A=json.load(open('align1.json'))
ends={round(b,2):k for k,(a,b,t) in enumerate(A)}
BEAT={'r2','h3','g2','n3','m2','s2'}   # end of an artist beat
LEAD=.20
def cap(s):
    for b,k in ends.items():
        if abs(s-b)<.06:
            key=A[k][2]
            return .42 if key=='hook' else (.40 if key in BEAT else .30)
    return .20
pieces=[np.zeros(int(LEAD*SR),np.float32)]; tmap=[]; cur=0.0; newt=LEAD
for s,e in sil:
    seg=x[int(cur*SR):int(s*SR)]; tmap.append((cur,s,newt)); pieces.append(seg); newt+=len(seg)/SR
    k=min(e-s,cap(s)); m=(s+e)/2; p=x[int((m-k/2)*SR):int((m+k/2)*SR)]; pieces.append(p*np.linspace(1,1,len(p))); newt+=len(p)/SR; cur=e
seg=x[int(cur*SR):]; tmap.append((cur,len(x)/SR,newt)); pieces.append(seg)
y=np.concatenate(pieces)
w=wave.open(OUT,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes()); w.close()
def mp(t):
    for a0,b0,n0 in tmap:
        if a0-1e-3<=t<=b0+1e-3: return n0+(t-a0)
    best=min(tmap,key=lambda r:min(abs(t-r[0]),abs(t-r[1]))); return best[2]+(min(max(t,best[0]),best[1])-best[0])
L=[[round(mp(a),3),round(mp(b),3),t] for a,b,t in A]
json.dump({'tmap':tmap,'total':round(len(y)/SR,2),'lines':L},open('timeline1.json','w'),indent=1)
print('total',round(len(y)/SR,2)); [print(l) for l in L]
