from sD import *
import sys,time,importlib
for x in ('sE','sF','sG','sH'):
    try: m=importlib.import_module(x); globals().update({k:v for k,v in vars(m).items() if not k.startswith('__')})
    except ModuleNotFoundError as e:
        if e.name!=x: raise
if __name__=='__main__':
    o=[]
    for a in sys.argv[1:]:
        n,x=a.split('@'); t=time.time(); f=[v for k,v in SH.items() if k.startswith(n)][0][2]; o.append(f(float(x))); print(a,round(time.time()-t,2),flush=True)
    save(np.hstack(o),'s.jpg',88)
