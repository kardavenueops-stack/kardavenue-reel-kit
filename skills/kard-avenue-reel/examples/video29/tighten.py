"""Tighten VO pauses (playbook: .32 between lines, .42 after hook, .22-.3 inside, emotional beats kept longer). Writes assets/vo.wav + tmap.json."""
import numpy as np, json, subprocess, wave
subprocess.run(['ffmpeg','-v','error','-y','-i','assets/vo_raw.wav','-ac','1','-ar','48000','/tmp/vo48.wav'],check=True)
w=wave.open('/tmp/vo48.wav'); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)
G=[(0,1.39,.12),(1.97,2.355,.35),(5.966,6.588,.42),(8.422,9.572,.32),(10.688,11.088,.25),(13.009,13.555,.3),(14.15,14.564,.35),(15.809,16.393,.32),
(20.368,21.02,.32),(22.246,22.699,.25),(25.291,26.052,.32),(26.436,26.925,.35),(29.965,30.614,.32),(31.864,32.239,.33),(33.674,34.333,.32),(34.7,35.264,.3),
(37.033,37.748,.32),(38.951,39.356,.25),(41.776,42.356,.32),(43.767,44.187,.25),(45.302,45.983,.45),(46.849,47.183,.3),(50.314,50.684,.28),(52.303,53.167,.32),
(54.313,54.744,.38),(56.696,57.225,.32),(58.638,59.161,.3),(60.196,61.052,.32),(64.089,64.606,.3),(66.109,66.799,.32),(67.891,68.281,.28),(69.47,70.047,.32)]
out=[]; cur=0; tm=[]; t_new=0
for a,b,tg in G:
    L=b-a
    if L<=tg: continue
    mid=(a+b)/2; ca=mid-tg/2; cb=mid+tg/2   # keep [a,ca] + [cb,b] ... remove (ca+tg/2? ) -> keep tg total
    keep_a=a+tg/2; keep_b=b-tg/2
    seg=x[int(cur*sr):int(keep_a*sr)]; out.append(seg); tm.append((cur,t_new)); t_new+=len(seg)/sr; cur=keep_b
seg=x[int(cur*sr):]; out.append(seg); tm.append((cur,t_new)); t_new+=len(seg)/sr
# 10ms crossfades at joins
y=out[0]
for s in out[1:]:
    n=480; f=np.linspace(0,1,n); y=np.concatenate([y[:-n], y[-n:]*(1-f)+s[:n]*f, s[n:]])
y=np.clip(y,-32767,32767).astype(np.int16)
o=wave.open('assets/vo.wav','w'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes(y.tobytes()); o.close()
json.dump({'map':tm,'total':len(y)/sr},open('tmap.json','w')); print('new total',round(len(y)/sr,2))
