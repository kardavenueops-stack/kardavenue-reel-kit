import json,subprocess,wave,numpy as np,sys
SRC=sys.argv[1]; OUT=sys.argv[2]; SR=24000
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',SRC,'-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
sil=[tuple(map(float,l.split()))[:2] for l in open('sil.txt')]
L=[(0,10.79),(11.58,15.33),(15.88,21.80),(23.50,28.68),(29.72,35.71),(36.86,41.73),(42.71,48.58),(49.44,58.77),(59.68,72.11),(72.60,81.98),(82.56,85.91),(86.68,len(x)/SR)]
ends={round(b,2) for a,b in L}
CAP_LINE={0:.45,1:.45,2:.40}  # after line k
def cap(s):
    for k,(a,b) in enumerate(L):
        if abs(s-b)<.03: return CAP_LINE.get(k,.32)
    return .22
LEAD=.15
pieces=[np.zeros(int(LEAD*SR),np.float32)]; tmap=[]; cur=0.0; newt=LEAD
for s,e in sil:
    if s<0.05: cur=e; continue
    seg=x[int(cur*SR):int(s*SR)]; tmap.append((cur,s,newt)); pieces.append(seg); newt+=len(seg)/SR
    k=min(e-s,cap(s)); m=(s+e)/2; p=x[int((m-k/2)*SR):int((m+k/2)*SR)]; pieces.append(p); newt+=len(p)/SR; cur=e
seg=x[int(cur*SR):]; tmap.append((cur,len(x)/SR,newt)); pieces.append(seg)
y=np.concatenate(pieces)
w=wave.open(OUT,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes()); w.close()
def mp(t):
    for a0,b0,n0 in tmap:
        if a0-1e-3<=t<=b0+1e-3: return n0+(t-a0)
    r=min(tmap,key=lambda r:min(abs(t-r[0]),abs(t-r[1]))); return r[2]+(min(max(t,r[0]),r[1])-r[0])
lines=[[round(mp(a),3),round(mp(b),3)] for a,b in L]
json.dump({'total':round(len(y)/SR,3),'lines':lines,'tmap':tmap},open(OUT+'.json','w'),indent=1)
print(round(len(y)/SR,2)); print(lines)
