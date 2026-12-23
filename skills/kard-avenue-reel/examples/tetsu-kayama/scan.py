from comp import *; import time
Q.update(W=270,H=480,ss=2); ts=np.arange(15.3,68.8,.36); o=[]; t0=time.time()
for t in ts: a=overlay(raw(float(t)),float(t)).copy(); cv2.putText(a,f'{t:.1f}',(6,470),0,.6,(255,255,0),2); o.append(a)
print(len(o),time.time()-t0)
c=15
for k in range(0,len(o),c*2*1):
    g=o[k:k+30]; g+= [np.zeros_like(g[0])]*(30-len(g)); save(np.vstack([np.hstack(g[:15]),np.hstack(g[15:])])[::1,::1],f'scan{k//30}.jpg',80)
Q.update(W=1080,H=1920,ss=2)
for t in (0.5,6.,12.,21.,27.,45.,55.,66.): a=time.time(); raw(t); a1=time.time(); raw(t+.03); print(t,round(a1-a,2),round(time.time()-a1,2))
